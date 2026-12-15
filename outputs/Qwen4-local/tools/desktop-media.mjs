// Runs inside the local Desktop composer, before its 8 MiB per-attachment check.
// The Windows profile decodes only a deliberately attached File on its own
// authenticated loopback daemon. Independent browser-only hosts retain their fallback.
import {nativeVideoAttachments} from "./native-video-client.mjs";
const MiB = 1024 * 1024;
const directImages = new Set(["image/jpeg", "image/png", "image/webp"]);
const videoExtension = /\.(mp4|m4v|mov|webm|mkv|avi|ogv|3gp|mpeg|mpg|mts|m2ts)$/i;
const imageExtension = /\.(jpe?g|png|webp|bmp|gif|avif|heic|heif|tiff?)$/i;
const rasterMime = /^image\/(?:jpe?g|pjpeg|png|webp|bmp|x-ms-bmp|gif|avif|heic|heif|tiff)$/i;

function timeLabel(seconds) {
  const ms = Math.round(seconds * 1000);
  const minutes = Math.floor(ms / 60000);
  return minutes + ":" + String(Math.floor(ms / 1000) % 60).padStart(2, "0")
    + "." + String(ms % 1000).padStart(3, "0");
}

export function sampleTimes(duration) {
  if (!Number.isFinite(duration) || duration <= 0) throw new Error("The clip has no readable duration.");
  if (duration < 0.12) return [0];
  const count = Math.min(12, Math.max(2, Math.ceil(duration * 2) + 1));
  // Seeking exactly to duration can expose a blank frame in Chromium.
  const last = duration - Math.min(0.05, duration / 10);
  return Array.from({length: count}, (_, i) => i * last / (count - 1));
}

function waitForMedia(video, event, action, isCancelled, deadline) {
  return new Promise((resolve, reject) => {
    function done(error) {
      clearTimeout(timer);
      clearInterval(watcher);
      video.removeEventListener(event, success);
      video.removeEventListener("error", failed);
      if (error) reject(error);
      else resolve();
    }
    const success = () => done();
    const failed = () => done(new Error("This video could not be decoded. Try an H.264 MP4 or a WebM clip."));
    const timer = setTimeout(() => done(new Error("The browser decoder timed out.")),
      Math.max(0, Math.min(2400, deadline - performance.now())));
    const watcher = setInterval(() => { if (isCancelled()) done(new Error("Attachment cancelled.")); }, 150);
    video.addEventListener(event, success, {once: true});
    video.addEventListener("error", failed, {once: true});
    try { action(); } catch (error) { done(error); }
  });
}

function jpeg(canvas) {
  return new Promise((resolve, reject) => canvas.toBlob(
    blob => blob ? resolve(blob) : reject(new Error("The frame could not be encoded.")), "image/jpeg", 0.89
  ));
}

function imageFile(blob, name) {
  return {mediaType: blob.type, file: new File([blob], name, {type: blob.type})};
}

const strip = (name) => (name.replace(/\.[^.]+$/, "").replace(/[\u0000-\u001f]/g, " ").slice(0, 88) || "Clip");

async function browserVideo(file, isCancelled) {
  const video = document.createElement("video");
  video.muted = true;
  video.playsInline = true;
  video.preload = "auto";
  const url = URL.createObjectURL(file);
  const frames = [];
  const deadline = performance.now() + 5500;
  try {
    await waitForMedia(video, "loadeddata", () => { video.src = url; }, isCancelled, deadline);
    if (!Number.isFinite(video.duration)) {
      // MediaRecorder WebM files can omit the duration header.
      await waitForMedia(video, "seeked", () => { video.currentTime = 1e10; }, isCancelled, deadline);
    }
    const duration = video.duration;
    const times = sampleTimes(duration);
    const width = video.videoWidth, height = video.videoHeight;
    if (!(width > 0 && height > 0)) throw new Error("This file has no decodable picture track.");
    const scale = Math.min(1, 600 / width, 440 / height);
    const frameWidth = Math.max(1, Math.round(width * scale));
    const frameHeight = Math.max(1, Math.round(height * scale));
    for (const second of times) {
      if (isCancelled()) throw new Error("Attachment cancelled.");
      if (Math.abs(video.currentTime - second) > 0.0001) {
        await waitForMedia(video, "seeked", () => { video.currentTime = second; }, isCancelled, deadline);
      }
      const bitmap = await createImageBitmap(video, {resizeWidth: frameWidth, resizeHeight: frameHeight});
      frames.push({time: second, bitmap});
    }
    return {duration, frames};
  } catch (error) {
    for (const {bitmap} of frames) bitmap.close();
    throw error;
  } finally {
    video.removeAttribute("src");
    video.load();
    URL.revokeObjectURL(url);
  }
}

async function clipAttachments(file, isCancelled) {
  let decoded;
  try {
    decoded = await browserVideo(file, isCancelled);
  } catch {
    if (isCancelled()) throw new Error("Attachment cancelled.");
    const {softwareVideo} = await import("./software-video.mjs");
    decoded = await softwareVideo(file, sampleTimes, isCancelled);
  }
  const {duration, frames} = decoded;
  const images = [];
  try {
    const first = frames[0].bitmap;
    const tileWidth = Math.max(224, first.width), tileHeight = first.height + 36;
    for (let start = 0; start < frames.length; start += 6) {
      if (isCancelled()) throw new Error("Attachment cancelled.");
      const group = frames.slice(start, start + 6);
      const cols = Math.min(group.length, first.width >= first.height ? 2 : 3);
      const canvas = document.createElement("canvas");
      canvas.width = cols * tileWidth;
      canvas.height = 40 + Math.ceil(group.length / cols) * tileHeight;
      const ctx = canvas.getContext("2d", {alpha: false});
      if (!ctx) throw new Error("The video frame canvas is unavailable.");
      ctx.fillStyle = "#101216";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "white";
      ctx.font = "bold 21px system-ui";
      ctx.fillText(strip(file.name) + "  ·  " + timeLabel(duration), 8, 27, canvas.width - 16);
      for (const [j, frame] of group.entries()) {
        const x = (j % cols) * tileWidth, y = 40 + Math.floor(j / cols) * tileHeight;
        ctx.drawImage(frame.bitmap, x + (tileWidth - first.width) / 2, y, first.width, first.height);
        ctx.font = "bold 20px system-ui";
        ctx.fillText((start + j + 1) + "/" + frames.length + "   " + timeLabel(frame.time), x + 8, y + first.height + 25);
      }
      // The regular named attachment lane sends an image MIME type and also
      // carries its filename into the model's text metadata on later turns.
      const times = group.map(f => f.time.toFixed(3) + "s").join(" ");
      const label = "Video frames " + (start + 1) + "-" + (start + group.length) + " of " + frames.length
        + " at " + times + " (duration " + duration.toFixed(3) + "s) - " + strip(file.name) + ".jpg";
      images.push(imageFile(await jpeg(canvas), label));
      canvas.width = canvas.height = 1;
    }
    return images;
  } finally {
    for (const {bitmap} of frames) bitmap.close();
  }
}

async function normalizeStill(candidate) {
  const {file, mediaType} = candidate;
  if (directImages.has(mediaType) && file.size <= 8 * MiB) return candidate;
  const bitmap = await createImageBitmap(file, {imageOrientation: "from-image"});
  try {
    const ratio = Math.min(1, 1792 / Math.max(bitmap.width, bitmap.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(bitmap.width * ratio));
    canvas.height = Math.max(1, Math.round(bitmap.height * ratio));
    const ctx = canvas.getContext("2d", {alpha: false});
    if (!ctx) throw new Error("The image canvas is unavailable.");
    ctx.fillStyle = "white";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    return imageFile(await jpeg(canvas), strip(file.name) + ".jpg");
  } finally { bitmap.close(); }
}

export async function prepareDesktopMedia(transfer, isCancelled, notice, host) {
  const result = {...transfer, imageCandidates: [], fileCandidates: []};
  for (const candidate of [...transfer.imageCandidates, ...transfer.fileCandidates]) {
    if (isCancelled()) break;
    const {file, mediaType} = candidate;
    try {
      if (mediaType.startsWith("video/") || videoExtension.test(file.name)) {
        if (host) {
          const sheets = await nativeVideoAttachments(file, host, isCancelled);
          result.imageCandidates.push(...sheets);
        } else {
          const sheets = await clipAttachments(file, isCancelled);
          result.fileCandidates.push(...sheets);
        }
      } else if (rasterMime.test(mediaType) || (imageExtension.test(file.name) && !mediaType.startsWith("text/"))) {
        result.imageCandidates.push(await normalizeStill(candidate));
      } else {
        result.fileCandidates.push(candidate);
      }
    } catch (error) {
      if (!isCancelled() && error?.name !== "AbortError") {
        const reason = error?.message || "Could not read this attachment.";
        notice("error", file.name + " — " + reason + " This file was not attached.");
      }
    }
  }
  return result;
}
