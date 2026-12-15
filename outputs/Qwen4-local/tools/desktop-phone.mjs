// Apply the operator's saved mobile preference to Qwen's official,
// separately authenticated Remote Access listener. Never hand off the
// primary listener's credential.
import {spawn} from "node:child_process";
import {readFile} from "node:fs/promises";
import {networkInterfaces} from "node:os";
import path from "node:path";

const python = __HOST_PYTHON__;
const helper = __HOST_HELPER__;
const profiles = __HOST_PROFILES__;
let entrance;
const ip4 = value => (value || "").replace(/^::ffff:/, "");

export function privatePhoneRequest(req, kind) {
  const peer = ip4(req.socket.remoteAddress).split(".").map(Number);
  return kind === "remote-access" && !!entrance && ip4(req.socket.localAddress) === entrance.address &&
    req.socket.localPort === entrance.port && peer.length === 4 && peer[0] === 100 && peer[1] >= 64 && peer[1] <= 127;
}

function handoff(status) {
  return new Promise((resolve, reject) => {
    const env = {};
    for (const key of ["SystemRoot","PATH","TEMP","TMP","LOCALAPPDATA","APPDATA","USERPROFILE","ProgramFiles"]) {
      if (process.env[key]) env[key] = process.env[key];
    }
    const child = spawn(python, ["-I","-B",helper,"publish"], {env,windowsHide:true,stdio:["pipe","ignore","ignore"]});
    child.once("error",reject);
    child.stdin.on("error",()=>{});
    child.once("close",code=>code===0?resolve():reject(new Error("local handoff unavailable")));
    child.stdin.end(JSON.stringify({url:status.url,token:status.token}));
  });
}

export function enableConfiguredPhone(service) {
  const home = path.resolve(process.env.QWEN_HOME || ".").toLowerCase();
  if (process.env.QWEN_LOCAL_DESKTOP !== "1" || !profiles.some(p=>path.resolve(p).toLowerCase() === home)) return;
  const config = path.join(process.env.LOCALAPPDATA,"LocalQwenDesktop","host","phone.json");
  let running = false, granted = false, published = "";
  async function sync() {
    if (running) return;
    running = true;
    try {
      const cfg = JSON.parse(await readFile(config, "utf8"));
      if (!cfg.enabled) {
        if (entrance && service.status().generation === entrance.generation) await service.disable();
        entrance = undefined;
        return;
      }
      const nic = Object.entries(networkInterfaces()).some(([name, addresses]) =>
        /tailscale/i.test(name) && addresses?.some(a=>a.family === "IPv4" && a.address === cfg.address));
      if (!nic || !Number.isInteger(cfg.shell_port) || cfg.shell_port < 1024 || cfg.shell_port > 65535) return;
      let status = service.status();
      if (!status.active) {
        entrance = undefined;
        if (granted) return; // An explicit revocation holds for this app run.
        status = await service.enable({address:cfg.address,port:cfg.shell_port,origins:[]});
        granted = true;
      }
      if (!granted || status.address !== cfg.address || status.port !== cfg.shell_port) return;
      entrance = {address:status.address,port:status.port,generation:status.generation};
      if (published !== status.generation) {
        await handoff(service.reveal());
        published = status.generation;
      }
    } catch { /* The local Desktop continues if the private network is offline. */ }
    finally { running=false; }
  }
  void sync();
  setInterval(sync,5000).unref();
}
