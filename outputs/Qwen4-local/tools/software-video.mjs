// Called only for the File selected in this attachment operation. WORKERFS
// gives the offline decoder seekable ranges over the Blob without copying
// the whole video into WebAssembly memory or writing it to disk.
import {FFmpeg} from "./video-decoder/ffmpeg/index.js";

const asset = name => new URL("./video-decoder/core/" + name, import.meta.url).href;
const inputOptions = ["-protocol_whitelist", "file,pipe"];
const scaleFilter = "scale=w='min(600,iw)':h='min(440,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1,showinfo";
const packetLimit = 300000;

function number(value) {
  if (value === null || value === undefined || value === "") return NaN;
  const n = Number(value);
  return Number.isFinite(n) ? n : NaN;
}

async function packetDuration(decoder, src) {
  // Some valid WebM recordings omit a duration header. Read timestamps only;
  // this pass does not decode or accumulate the source video frames.
  const code = await decoder.ffprobe(["-v", "error", ...inputOptions, "-select_streams", "V:0",
    "-read_intervals", "%+#" + (packetLimit + 1), "-show_entries", "packet=pts_time,duration_time",
    "-of", "csv=p=0", "-o", "/packets.csv", src], 14000);
  if (code > 0) return NaN;
  const csv = await decoder.readFile("/packets.csv", "utf8");
  let first = Infinity, end = -Infinity, count = 0;
  for (const line of csv.split("\n")) {
    if (!line.trim()) continue;
    const [pts, span] = line.split(",").map(number);
    if (++count > packetLimit) return NaN;
    if (Number.isFinite(pts)) {
      first = Math.min(first, pts);
      end = Math.max(end, pts + (span > 0 ? span : 0));
    }
  }
  return end > first ? end - first : NaN;
}

async function describe(decoder, src) {
  const code = await decoder.ffprobe(["-v", "error", ...inputOptions, "-select_streams", "V:0",
    "-show_entries", "stream=index,width,height,duration,start_time,avg_frame_rate:format=duration,start_time",
    "-of", "json", "-o", "/probe.json", src], 12000);
  // This pinned FFprobe wrapper can return its initial -1 sentinel after a
  // successful C return. Validate the fresh JSON instead of treating it as a failure.
  if (code > 0) throw new Error("The local decoder could not read the video container.");
  let probe;
  try { probe = JSON.parse(await decoder.readFile("/probe.json", "utf8")); }
  catch { throw new Error("The local decoder could not read the video container."); }
  const track = probe.streams?.[0];
  if (!(track?.width > 0 && track.height > 0)) throw new Error("This file has no readable video track.");
  const fileStart = number(probe.format?.start_time) || 0;
  const trackStart = number(track.start_time);
  const offset = Number.isFinite(trackStart) ? Math.max(0, trackStart - fileStart) : 0;
  let duration = number(track.duration);
  if (!(duration > 0)) duration = number(probe.format?.duration) - offset;
  if (!(duration > 0)) duration = await packetDuration(decoder, src);
  if (!(duration > 0)) throw new Error("The local decoder could not establish a timeline for this clip.");
  const [rate, divisor] = String(track.avg_frame_rate || "").split("/").map(number);
  const framePeriod = rate > 0 && divisor > 0 ? divisor / rate : 0.1;
  return {duration, offset, framePeriod};
}

async function capture(decoder, src, seek, offset, end, slowerSeek, takeLast = false) {
  let pts;
  const log = ({message}) => {
    const match = /\bn:\s*\d+\s+pts:\s*[-\d]+\s+pts_time:([-\d.e+]+)/i.exec(message);
    if (match && (takeLast || pts === undefined)) pts = number(match[1]);
  };
  decoder.on("log", log);
  try {
    const at = (seek + offset).toFixed(6);
    // Input seeking uses the container's index. Output seeking also works for
    // short recordings whose muxer wrote no usable index.
    const seekInput = slowerSeek ? ["-i", src] : ["-ss", at, "-i", src];
    const filter = slowerSeek ? "select='gte(t," + at + ")'," + scaleFilter : scaleFilter;
    const frameLimit = takeLast ? ["-update", "1"] : ["-frames:v", "1"];
    const code = await decoder.exec(["-hide_banner", "-loglevel", "info", ...inputOptions,
      "-copyts", "-start_at_zero", ...seekInput, "-map", "0:V:0", "-an", "-sn", "-dn",
      "-vf", filter, "-vsync", "0", ...frameLimit, "-threads", "1",
      "-c:v", "mjpeg", "-q:v", "4", "-f", "image2", "/frame.jpg"], 18000);
    if (code > 0) return null;
    let bytes;
    try { bytes = await decoder.readFile("/frame.jpg"); } catch { return null; }
    if (!bytes.length || !Number.isFinite(pts)) return null;
    const time = Math.max(0, pts - offset);
    if (time > end + 0.2) return null;
    const bitmap = await createImageBitmap(new Blob([bytes], {type: "image/jpeg"}));
    return {time, bitmap};
  } finally {
    decoder.off("log", log);
    // An empty end-of-stream seek must never return a previous sample.
    await decoder.deleteFile("/frame.jpg").catch(() => {});
  }
}

export async function softwareVideo(file, sampleTimes, isCancelled) {
  const decoder = new FFmpeg();
  const frames = [];
  const start = performance.now();
  let limit = start + 15000, stopped = "";
  const watcher = setInterval(() => {
    if (isCancelled()) stopped = "Attachment cancelled.";
    else if (performance.now() > limit) stopped = "The local video decoder timed out.";
    if (stopped) decoder.terminate();
  }, 120);
  try {
    await decoder.load({coreURL: asset("ffmpeg-core.js"), wasmURL: asset("ffmpeg-core.wasm")});
    limit = start + 95000;
    await decoder.createDir("/input");
    const ext = /\.([a-z0-9]{1,8})$/i.exec(file.name)?.[1].toLowerCase() || "bin";
    const name = "clip." + ext, src = "/input/" + name;
    if (!await decoder.mount("WORKERFS", {blobs: [{name, data: file}]}, "/input")) {
      throw new Error("The local video reader could not open the selected file.");
    }
    const {duration, offset, framePeriod} = await describe(decoder, src);
    const times = sampleTimes(duration);
    for (let i = 0; i < times.length; i++) {
      if (isCancelled()) throw new Error("Attachment cancelled.");
      const last = i === times.length - 1 && i > 0;
      const target = last ? Math.max(0, duration - Math.max(framePeriod * 2, 0.6)) : times[i];
      // Keep the actual last decoded frame, including its PTS. A nominal
      // seek to duration minus 50 ms can land after the final video packet.
      let frame = await capture(decoder, src, target, offset, duration, false, last);
      if (!frame && last) {
        const preceding = frames.at(-1)?.time ?? 0;
        frame = await capture(decoder, src, Math.max(0, preceding - framePeriod), offset, duration, false, true);
      }
      if (!frame && duration < 120) frame = await capture(decoder, src, target, offset, duration, true, last);
      if (!frame) throw new Error("The local decoder could not extract a frame near " + target.toFixed(1) + " seconds.");
      if (frames.length && frame.time <= frames[frames.length - 1].time + 0.001) {
        frame.bitmap.close();
        continue;
      }
      frames.push(frame);
    }
    if (!frames.length) throw new Error("The local decoder found no usable video frames.");
    return {duration, frames};
  } catch (error) {
    for (const {bitmap} of frames) bitmap.close();
    if (stopped) throw new Error(stopped);
    throw error instanceof Error ? error : new Error("The local video decoder could not finish this clip.");
  } finally {
    clearInterval(watcher);
    decoder.terminate();
  }
}
