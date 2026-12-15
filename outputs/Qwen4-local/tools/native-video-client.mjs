const messages = {
  no_video:"This file has no video track.", no_frames:"The video track contains no readable frames.",
  unreadable:"The local decoder could not read this video.", missing_timeline:"The video has no usable timeline.",
  frame_size:"The source frames are too large for this decoder.", too_large:"The local intake limit is 2 GiB per clip.",
  busy:"Two clips are already being prepared. Try this one again when one finishes.",
  unavailable:"The local video helper could not start.", worker_failed:"The local video helper stopped.",
  stalled:"The local video helper stopped making progress.", cancelled:"Attachment cancelled.",
};

function progressRow(container, file, cancel) {
  const host = container?.closest?.("[data-web-shell-composer-content]") || container?.parentElement;
  if (!host) return {update() {}, remove() {}};
  const row = document.createElement("div");
  row.dataset.localVideoProgress = "true";
  row.style.cssText = "display:flex;gap:.7em;align-items:center;font:inherit;font-size:.86em;padding:.28em .5em";
  const status = document.createElement("span");
  status.setAttribute("role", "status");
  status.setAttribute("aria-live", "polite");
  const button = document.createElement("button");
  button.type = "button"; button.textContent = "Cancel"; button.onclick = cancel;
  row.append(status, button); host.append(row);
  return {update(text) { status.textContent = file.name + " · " + text; }, remove() { row.remove(); }};
}

function bytes64(encoded) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(encoded);
  const raw = atob(encoded), out = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
  return out;
}

const route = "/local-media/video-frames";
const phoneOrigin = "__CONFIGURED_QWEN_PHONE_ORIGIN__";
const probes = new WeakMap();

function localClient(workspace) {
  if (!workspace?.client || typeof workspace.client.requestRest !== "function") return undefined;
  // The page and its active daemon may have different origins. The private
  // destination is the workspace's daemon, exactly as for built-in attachments.
  const target = new URL(workspace.baseUrl || location.origin, location.href);
  const privatePhone = phoneOrigin === target.origin && location.origin === phoneOrigin;
  if (!["http:", "https:"].includes(target.protocol) ||
      (!["127.0.0.1", "localhost", "[::1]"].includes(target.hostname) && !privatePhone) ||
      target.username || target.password) {
    throw new Error("Choose the local Qwen workspace to prepare a video on this computer.");
  }
  return workspace.client;
}

async function post(client, body, signal, probe) {
  const response = await client.requestRest(route, {
    method:"POST", body, signal, redirect:"error", cache:"no-store", referrerPolicy:"no-referrer",
    headers:{"Content-Type":"application/octet-stream","X-Qwen-Local-Attachment":"video",
      ...(probe ? {"X-Qwen-Video-Check":probe} : {})},
  }, 0);
  if (!response.ok) {
    let code;
    try { code = (await response.json()).code; } catch {}
    if (response.status === 401) throw new Error("Desktop's active workspace connection needs to reconnect. Reconnect the local workspace and retry.");
    if (response.status === 403) throw new Error("The active connection is not authorized for this computer’s video decoder.");
    throw new Error(messages[code] || "The local video route returned HTTP " + response.status + ".");
  }
  return response;
}

// Exercise the actual composer's transport, including reading the response,
// once per workspace client. Neither handshake request carries any media.
export function checkComposerVideoConnection(workspace) {
  let client;
  try { client = localClient(workspace); } catch { return; }
  if (!client || probes.has(client)) return;
  const check = async () => {
    const signal = AbortSignal.timeout(8500);
    const first = await post(client, "", signal, "connect");
    const receipt = await first.json();
    if (receipt.check !== "video-composer-v1" || typeof receipt.receipt !== "string") return;
    const ack = await post(client, "", signal, receipt.receipt);
    if (ack.status !== 204) throw new Error("The local composer check was not acknowledged.");
  };
  probes.set(client, true);
  void check().catch(() => probes.delete(client));
}

export async function nativeVideoAttachments(file, host, isCancelled) {
  const controller = new AbortController();
  const cancel = () => controller.abort(new DOMException("Attachment cancelled.", "AbortError"));
  const view = progressRow(host.container, file, cancel);
  const group = crypto.randomUUID?.() || Array.from(crypto.getRandomValues(new Uint32Array(4)), n=>n.toString(16).padStart(8,"0")).join("");
  const sheets = [];
  let samples = 0, total = 0, done = false, last = performance.now(), bound;
  const watcher = setInterval(() => {
    if (isCancelled() || (bound && host.workspace()?.client !== bound)) cancel();
    else if (performance.now() - last > 55000) controller.abort(new Error("The local video connection stopped responding."));
  }, 180);
  function event(item) {
      if (item.event === "error") throw new Error(messages[item.code] || "The local decoder could not finish this clip.");
      if (item.event === "progress") {
        const phases = {reading:"Reading the selected clip…",opening:"Opening video track…",
          indexing:"Reading the video timeline…",rendering:"Building frame previews…"};
        view.update(item.phase === "sampling" ? "Sampling frames " + item.completed + "/" + item.total : phases[item.phase] || "Preparing video…");
      } else if (item.event === "sheet") {
        if (item.start !== samples || !Number.isInteger(item.total) || item.total < 1 || item.total > 12
            || (total && total !== item.total) || !Number.isFinite(item.duration) || item.duration <= 0
            || !Array.isArray(item.times) || !item.times.length || item.times.length > 6 || item.times.length + samples > item.total
            || !item.times.every((t, i) => Number.isFinite(t) && t >= 0 && t <= item.duration+.01 && (!i || t > item.times[i-1]))
            || item.mime !== "image/jpeg" || typeof item.data !== "string" || item.data.length > 4*1024*1024
            || typeof item.poster !== "string" || item.poster.length > 256*1024) throw new Error("Incomplete local frame data.");
        total = item.total;
        const name = "Video frames " + (samples+1) + "-" + (samples+item.times.length) + " of " + total
          + " at " + item.times.map(t=>t.toFixed(3)+"s").join(" ") + " (duration " + item.duration.toFixed(3) + "s) - "
          + file.name.replace(/\.[^.]*$/, "").replace(/[\u0000-\u001f]/g," ").slice(0,65) + ".jpg";
        const image = new File([bytes64(item.data)], name, {type:"image/jpeg"});
        sheets.push({file:image,mediaType:image.type,localVideo:{group,name,title:file.name,
          duration:item.duration,total,start:samples,end:samples+item.times.length,poster:"data:image/jpeg;base64,"+item.poster}});
        samples += item.times.length;
      } else if (item.event === "done") {
        done = samples > 0 && samples === total && item.frames === total;
      }
  }
  let reader;
  try {
    if (isCancelled()) cancel();
    view.update("Connecting to the local workspace…");
    const connectBy = performance.now() + 7000;
    while (!(bound = localClient(host.workspace()))) {
      controller.signal.throwIfAborted();
      if (performance.now() >= connectBy) throw new Error("The local workspace has not connected yet. Retry when the model picker is ready.");
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    controller.signal.throwIfAborted();
    view.update("Preparing video locally…");
    const res = await post(bound, file, controller.signal);
    if (!res.body || !res.headers.get("content-type")?.includes("application/x-ndjson")) {
      throw new Error("The workspace returned an unexpected video response.");
    }
    reader = res.body.getReader();
    const decoder = new TextDecoder();
    let pending = "";
    for (;;) {
      const packet = await reader.read();
      last = performance.now();
      pending += packet.done ? decoder.decode() : decoder.decode(packet.value, {stream:true});
      let newline;
      while ((newline = pending.indexOf("\n")) !== -1) {
        if (newline > 5*1024*1024) throw new Error("Local frame data is too large.");
        if (newline) event(JSON.parse(pending.slice(0, newline)));
        pending = pending.slice(newline + 1);
      }
      if (pending.length > 5*1024*1024) throw new Error("Incomplete local frame data.");
      if (packet.done) break;
    }
    if (pending.trim() || !done) throw new Error("The decoder finished without a complete set of frames.");
    return sheets;
  } catch (error) {
    if (controller.signal.aborted) throw controller.signal.reason;
    throw error;
  } finally {
    clearInterval(watcher);
    controller.abort();
    if (reader) reader.releaseLock();
    view.remove();
  }
}

// Each clip is one draft attachment with real, expandable frame thumbnails.
// The normal image pipeline still sends each timestamped sheet to the model.
export function localVideoCard(jsx, draft, image, index, preview, disabled) {
  const info = image.localVideo;
  const members = draft.pastedImages.map((im, ix) => ({im,ix})).filter(x => x.im.localVideo?.group === info.group);
  if (members[0]?.ix !== index) return null;
  const sec = info.duration < 60 ? Number(info.duration.toFixed(1)) + " s" : Math.floor(info.duration/60) + "m " + Math.floor(info.duration%60) + "s";
  return jsx.jsxs("div", {role:"group","aria-label":"Video attachment: "+info.title,"data-local-video-card":"true",
    style:{display:"inline-flex",alignItems:"center",gap:"7px",maxWidth:"100%",padding:"4px 7px",border:"1px solid color-mix(in srgb, currentColor 25%, transparent)",borderRadius:8},
    children:[
      ...members.map(({im}) => jsx.jsx("button",{type:"button",title:"View frames "+(im.localVideo.start+1)+"–"+im.localVideo.end,
        disabled:!preview,onClick:()=>preview?.("data:"+im.media_type+";base64,"+im.data),
        style:{border:0,padding:0,background:"transparent",cursor:"pointer"},children:jsx.jsx("img",{
          src:im.localVideo.poster,alt:"Video preview, frames "+(im.localVideo.start+1)+"–"+im.localVideo.end,
          style:{display:"block",width:48,height:42,objectFit:"cover",borderRadius:4}})},String(im.localVideo.start))),
      jsx.jsxs("span",{style:{minWidth:0,maxWidth:200},children:[jsx.jsx("strong",{style:{display:"block",overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"},children:info.title}),
        jsx.jsx("small",{children:"Video · "+sec+" · "+info.total+" frames"})]}),
      jsx.jsx("button",{type:"button",disabled,"aria-label":"Remove video "+info.title,title:"Remove video",
        onClick:()=>{for(const {ix} of [...members].reverse())draft.removeImage(ix);},children:"×"})
    ]},info.group);
}
