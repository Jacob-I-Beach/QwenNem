// Mounted behind the Desktop daemon's existing bearer and operator checks.
import {spawn} from "node:child_process";
import {randomUUID} from "node:crypto";
import {Transform} from "node:stream";
import {fileURLToPath} from "node:url";

const python = __PROJECT_PYTHON__;
const library = __VIDEO_LIBRARY__;
const worker = fileURLToPath(new URL(__VIDEO_WORKER_FILE__, import.meta.url));
const maxBytes = 2 * 1024 ** 3;
const loopback = addr => ["127.0.0.1", "::1", "::ffff:127.0.0.1"].includes(addr);

export function mountLocalVideo(app, operatorGate, isPrimary, isPhone) {
  if (process.env.QWEN_LOCAL_DESKTOP !== "1" || !process.env.QWEN_SERVER_TOKEN) return;
  let active = 0;
  const awaiting = new Map();
  let confirmedComposers = 0;
  function localOnly(req, res, next) {
    const origin = req.get("Origin");
    if (!(isPrimary(req) && loopback(req.socket.remoteAddress) || isPhone(req))
        || (origin && origin !== (req.socket.encrypted ? "https://" : "http://") + req.get("Host"))
        || req.get("X-Qwen-Local-Attachment") !== "video") {
      return res.status(403).json({code:"local_only"});
    }
    next();
  }
  app.get("/local-media/connection-status", operatorGate, localOnly, (_req, res) => {
    res.set("Cache-Control","no-store").json({confirmedComposers});
  });
  app.post("/local-media/video-frames", operatorGate, localOnly, (req, res) => {
    if (!req.is("application/octet-stream")) return res.status(415).json({code:"wrong_type"});
    const check = req.get("X-Qwen-Video-Check");
    if (check) {
      res.set("Cache-Control", "no-store");
      if (Number(req.get("Content-Length") || 0) !== 0 || req.get("Transfer-Encoding")) {
        return res.status(400).json({code:"probe_requires_empty_body"});
      }
      const now = Date.now();
      for (const [id, until] of awaiting) if (until < now) awaiting.delete(id);
      if (check === "connect") {
        if (awaiting.size >= 32) awaiting.delete(awaiting.keys().next().value);
        const receipt = randomUUID();
        awaiting.set(receipt, now + 15000);
        return res.json({check:"video-composer-v1",receipt});
      }
      if (!awaiting.delete(check)) return res.status(409).json({code:"expired_composer_check"});
      confirmedComposers++;
      return res.sendStatus(204);
    }
    const size = Number(req.get("Content-Length"));
    if (Number.isFinite(size) && size > maxBytes) return res.status(413).json({code:"too_large"});
    if (active >= 2) return res.status(429).json({code:"busy"});
    const child = spawn(python, ["-I", "-B", worker, library], {
      windowsHide:true, shell:false, stdio:["pipe","pipe","ignore"],
    });
    active++;
    res.status(200).set({"Content-Type":"application/x-ndjson; charset=utf-8",
      "Cache-Control":"no-store, no-transform", "X-Content-Type-Options":"nosniff"});
    res.flushHeaders();
    let bytes = 0, lastActivity = Date.now(), finished = false;
    const start = Date.now();
    const meter = new Transform({transform(chunk, encoding, next) {
      bytes += chunk.length;
      lastActivity = Date.now();
      if (bytes > maxBytes) return next(new Error("too_large"));
      next(null, chunk);
    }});
    const guard = setInterval(() => {
      if (Date.now() - lastActivity > 45000 || Date.now() - start > 300000) finish("stalled");
    }, 1500);
    guard.unref();
    function finish(error) {
      if (finished) return;
      finished = true;
      clearInterval(guard);
      req.unpipe(meter);
      meter.unpipe(child.stdin);
      child.stdout.unpipe(res);
      child.stdin.destroy();
      if (child.exitCode === null && child.signalCode === null) child.kill();
      if (!req.complete && !req.destroyed) req.resume();
      if (!res.destroyed && !res.writableEnded) {
        if (error) res.write(JSON.stringify({event:"error",code:error}) + "\n");
        res.end();
      }
    }
    meter.once("error", () => finish("too_large"));
    req.once("aborted", () => finish("cancelled"));
    req.once("error", () => finish("cancelled"));
    res.once("close", () => finish());
    child.once("error", () => finish("unavailable"));
    child.stdin.on("error", () => { /* Child close delivers a typed result. */ });
    child.stdout.on("data", () => { lastActivity = Date.now(); });
    child.once("close", code => { active--; finish(code === 0 ? null : "worker_failed"); });
    child.stdout.pipe(res, {end:false});
    req.pipe(meter).pipe(child.stdin);
  });
}
