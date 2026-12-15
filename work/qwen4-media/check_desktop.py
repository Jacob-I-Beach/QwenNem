"""Exercise the actual Desktop daemon/composer against an isolated loopback recorder."""
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
import secrets
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

WORK = Path(__file__).resolve().parent
APP = WORK.parents[1] / "outputs/Qwen4-local"
sys.path.insert(0, str(APP / "tools"))
from desktop_runtime import prepare_runtime

calls = []
agent_model = "qwen4-student-r1" if "--student" in sys.argv else "qwen4-local"
source_check = "--web" in sys.argv
decision_check = "--decision" in sys.argv


class Recorder(BaseHTTPRequestHandler):
    def log_message(self, *args): pass

    def answer(self, data, kind="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try: self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): pass

    def do_GET(self):
        if self.path == "/fixture-hours":
            self.answer(b"<html><body><p>The observatory opens at noon on Sundays.</p></body></html>", "text/html")
            return
        self.answer(json.dumps({"object": "list", "data": [{"id": agent_model, "object": "model"}]}).encode())

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        images, texts = [], []
        for message in req.get("messages", []):
            if message.get("role") not in ("user", "system", "developer"): continue
            content = message.get("content", "")
            if isinstance(content, str): texts.append(content); continue
            for part in content:
                if part.get("type") == "image_url":
                    data = base64.b64decode(part["image_url"]["url"].split(",", 1)[1], validate=True)
                    pic = Image.open(io.BytesIO(data)).convert("RGB")
                    colors = []
                    if pic.width == 640 and pic.height > 200:
                        for y in range(100, pic.height, 216):
                            for x in (150, 470):
                                rgb = pic.getpixel((x, y))
                                if max(rgb) > 90: colors.append(max(range(3), key=lambda j: rgb[j]))
                    images.append({"digest": hashlib.sha256(data).hexdigest(), "size": pic.size, "colors": colors})
                elif part.get("type") == "text": texts.append(part.get("text", ""))
        text = "\n".join(texts)
        wire = json.dumps(req.get("messages", [])) if source_check else ""
        checked_source = "Verified page excerpts:" in wire and "The observatory opens at noon on Sundays." in wire
        calls.append({"images": images, "timeline": "Video frames" in text and "duration" in text,
                      "policy": "Tool results supply evidence" in text, "prompt": "Fixture media check" in text,
                      "followup": "Fixture follow-up check" in text,
                      "stream": req.get("stream"), "effort": req.get("reasoning_effort", req.get("reasoning")),
                      "kwargs": req.get("chat_template_kwargs"), "source_verified": checked_source,
                      "recovery_instruction": "Finish this turn with a concise visible assistant reply" in json.dumps(req["messages"]),
                      "decision_request": "Fixture decision check" in text, "tool_count": len(req.get("tools",[])),
                      "wrong_quote_returned": "The fabricated observatory is open 24 hours." in wire})
        response = {"id": "chatcmpl-fixture", "created": 1, "model": agent_model}
        msg = {"role": "assistant", "content": (
            "Fixture follow-up acknowledged." if "Fixture follow-up check" in text else "Fixture delivery acknowledged."
        )}
        function = None
        private_only = False
        if decision_check and "Fixture decision check" in text and req.get("stream"):
            if not any(c.get("empty_probe_sent") for c in calls):
                private_only = True
                calls[-1]["empty_probe_sent"] = True
            else:
                msg["content"] = "Which fixture format do you want?"
        if source_check and "Passages needed for this question:" in text:
            msg["content"] = json.dumps({"excerpts": ["The observatory opens at noon on Sundays.",
                                                       "The fabricated observatory is open 24 hours.",
                                                       "Would you like me to try another source?"]})
        elif source_check and "Fixture source check" in text:
            if checked_source:
                msg["content"] = "Fixture verified web result received."
            elif not any(m.get("role") == "tool" for m in req["messages"]):
                function = ("tool_search", {"query": "select:web_fetch"})
            elif not any("fixture-hours" in str(m.get("tool_calls")) for m in req["messages"] if m.get("role") == "assistant"):
                function = ("tool_call", {"name": "web_fetch", "arguments": {
                    "url": f"http://127.0.0.1:{self.server.server_port}/fixture-hours",
                    "prompt": "Extract the observatory's Sunday opening time for the fixture."}})
            else:
                msg["content"] = "Fixture did not receive any verified web result."
            if function:
                msg["content"] = None
                msg["tool_calls"] = [{"id": "call_fixture_" + function[0], "type": "function",
                                      "function": {"name": function[0], "arguments": json.dumps(function[1])}}]
        if req.get("stream"):
            if function:
                chunks = [{"delta": {"role": "assistant", "tool_calls": [{"index": 0, **msg["tool_calls"][0]}]}},
                          {"delta": {}, "finish_reason": "tool_calls"}]
            else:
                chunks = [{"delta": {"role": "assistant", "reasoning_content": "PRIVATE_FIXTURE_MARKER"}},
                          *([] if private_only else [{"delta": {"content": msg["content"]}}]),
                          {"delta": {}, "finish_reason": "stop"}]
            body = "".join("data: " + json.dumps({**response, "object": "chat.completion.chunk",
                           "choices": [{"index": 0, **delta}]}) + "\n\n" for delta in chunks) + "data: [DONE]\n\n"
            self.answer(body.encode(), "text/event-stream")
        else:
            self.answer(json.dumps({**response, "object": "chat.completion", "choices": [
                {"index": 0, "message": msg, "finish_reason": "stop"}]}).encode())


def unused_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    runtime = prepare_runtime()
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        scratch = Path(d)
        workspace = scratch / "workspace"
        profile = scratch / "profile"
        workspace.mkdir()
        profile.mkdir()
        recorder = ThreadingHTTPServer(("127.0.0.1", 0), Recorder)
        threading.Thread(target=recorder.serve_forever, daemon=True).start()
        model_url = "http://127.0.0.1:" + str(recorder.server_port) + "/v1"
        configured = (APP.parent / "Qwen4-weight-transfer/desktop-profile" if "--student" in sys.argv
                      else APP / "state/qwen-desktop-profile")
        cfg = json.loads((configured / "settings.json").read_text(encoding="utf-8"))
        cfg["modelProviders"]["openai"] = [m for m in cfg["modelProviders"]["openai"] if m["id"] == agent_model]
        cfg["modelProviders"]["openai"][0]["baseUrl"] = model_url
        if "--student" in sys.argv:
            cfg["modelProviders"]["openai"][0]["generationConfig"]["reasoning"] = {"effort": "xhigh"}
        cfg["mcpServers"] = {}
        cfg["hooks"] = {"Stop": cfg["hooks"]["Stop"]}
        if decision_check:
            probe = scratch / "observe_stop.py"
            probe.write_text("""import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from visible_reply import on_stop
ev=json.load(sys.stdin);out=on_stop(ev);p=Path(ev.get('transcript_path',''))
try:
 rows=[json.loads(line) for line in p.open(encoding='utf-8')][-26:]
except (OSError, ValueError):rows=[]
shape=[(r.get('type'),r.get('promptId'),r.get('daemonPromptId'),[(list(q),q.get('thought',False)) for q in r.get('message',{}).get('parts',[])]) for r in rows if r.get('type') in ('user','assistant','tool_result')]
with open(sys.argv[2],'a',encoding='utf-8') as f:f.write(json.dumps({'pid':ev.get('prompt_id'),'type':type(ev.get('last_assistant_message')).__name__,'last_len':len(ev.get('last_assistant_message') or ''),'active':ev.get('stop_hook_active'),'is_file':p.is_file(),'shape':shape,'decision':out.get('decision')})+'\\n')
print(json.dumps(out))
""",encoding="utf-8")
            cfg["hooks"]["Stop"][0]["hooks"][0]["args"] = ["-I","-B",str(probe),str(APP/"tools"),str(scratch/"stop-observations.jsonl")]
        if source_check:
            cfg["permissions"]["allow"] += ["web_fetch", "tool_call", "tool_search"]
            cfg["tools"] = {"approvalMode": "yolo"}  # Only in the temp, recorder-backed probe.
        (profile / "settings.json").write_text(json.dumps(cfg), encoding="utf-8")
        (profile / "QWEN.md").write_bytes((configured / "QWEN.md").read_bytes())
        port = unused_port()
        address = f"http://127.0.0.1:{port}"
        token = secrets.token_hex(32)
        env = dict(os.environ, QWEN_HOME=str(profile), QWEN_SERVER_TOKEN=token, OPENAI_BASE_URL=model_url, OPENAI_API_KEY="fixture",
                   OPENAI_MODEL=agent_model, QWEN_LOCAL_DESKTOP="1", QWEN_TELEMETRY_ENABLED="false",
                   QWEN_CODE_MODELS_DEV_REFRESH="off", QWEN_USAGE_STATISTICS_ENABLED="false",
                   QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1", QWEN_CODE_DISABLE_PRECONNECT="1",
                   NODE_OPTIONS='--require "' + (APP / "tools/loopback-only.cjs").as_posix() + '"')
        env.pop("QWEN_LOCAL_ROUTE_LOG", None)
        console = (scratch / "test-daemon.log").open("w", encoding="utf-8")
        proc = subprocess.Popen([str(runtime / "node/node.exe"), str(runtime / "lib/cli-entry.js"), "serve",
                                 "--port", str(port), "--hostname", "127.0.0.1", "--require-auth", "--workspace", str(workspace),
                                 "--no-open"], env=env, cwd=workspace, stdout=console, stderr=console,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            until = time.monotonic() + 45
            while time.monotonic() < until:
                try:
                    with urllib.request.urlopen(address, timeout=.5): break
                except OSError: time.sleep(.2)
            else: raise RuntimeError("Isolated Desktop daemon did not start")
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(channel="msedge", headless=True,
                                   args=["--disable-background-networking", "--autoplay-policy=no-user-gesture-required"])
                page = browser.new_page(viewport={"width": 1280, "height": 850})
                issues = []
                page.on("pageerror", lambda e: issues.append(str(e)[:220]))
                page.on("console", lambda m: issues.append(m.text[:220]) if m.type in ("error", "warning") else None)
                page.set_default_timeout(12000)
                page.goto(address+"/#token="+token)
                page.wait_for_timeout(1000)
                edit = page.locator('[contenteditable="true"]:visible,textarea:visible')
                if not edit.count():
                    btn = page.get_by_role("button", name="New session", exact=True)
                    if btn.count(): btn.first.click()
                edit.first.wait_for(state="visible")
                asset = json.loads((runtime / "local-profile.json").read_text(encoding="utf-8"))["media"]
                limits = page.evaluate("""async asset => {
                  const {sampleTimes,prepareDesktopMedia}=await import('/assets/'+asset);
                  const text=new File(['a table'],'table.txt',{type:'text/plain'});
                  const svg=new File(['<svg/>'],'drawing.svg',{type:'image/svg+xml'});
                  const bad=new File(['not media'],'broken.webm',{type:'video/webm'});
                  const input={claimed:true,imageCandidates:[],fileCandidates:[text,svg,bad].map(file=>({file,mediaType:file.type})),rejected:[]};
                  const notes=[];const prepared=await prepareDesktopMedia(input,()=>false,(type,msg)=>notes.push(type));
                  return {names:prepared.fileCandidates.map(c=>c.file.name),notices:notes,images:prepared.imageCandidates.length,
                    veryShort:sampleTimes(.08),long:sampleTimes(3600)};
                }""", asset)
                assert limits["names"] == ["table.txt","drawing.svg"] and limits["notices"] == ["error"]
                assert limits["images"] == 0 and limits["veryShort"] == [0] and len(limits["long"]) == 12
                assert limits["long"][0] == 0 and 3599 < limits["long"][-1] < 3600
                # Generate test inputs from nothing, entirely in this isolated browser.
                clip = page.evaluate("""async () => {
                  const canvas=document.createElement('canvas'); canvas.width=320; canvas.height=180;
                  const c=canvas.getContext('2d'), stream=canvas.captureStream(15);
                  const recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8'});
                  const parts=[];recorder.ondataavailable=e=>parts.push(e.data);
                  const end=new Promise(resolve=>recorder.onstop=resolve); recorder.start();
                  for(let i=0;i<30;i++){c.fillStyle=i<10?'#ec1010':i<20?'#10de10':'#1020ed';
                    c.fillRect(0,0,320,180);c.fillStyle='white';c.fillRect(i*6,120,22,22);
                    await new Promise(resolve=>setTimeout(resolve,66));}
                  recorder.stop(); await end; stream.getTracks().forEach(t=>t.stop());
                  return Array.from(new Uint8Array(await new Blob(parts).arrayBuffer()));
                }""")
                clip = bytes(clip)
                picture = Image.new("RGB", (256, 160), (32, 94, 217))
                ImageDraw.Draw(picture).rectangle((20, 45, 75, 120), fill=(244, 187, 0))
                buf = io.BytesIO()
                picture.save(buf, format="PNG")
                png = buf.getvalue()
                edit.first.fill("Fixture media check. What is in the picture and what changes in the clip?")
                # A normal composer drop exercises the native transfer queue, uploader and ACP child.
                transfer = page.evaluate_handle("""({png, clip})=>{
                  const dt=new DataTransfer();
                  dt.items.add(new File([new Uint8Array(png)],'fixture.png',{type:'image/png'}));
                  // EBML Void padding makes a valid clip bigger than the stock 8 MiB intake limit.
                  const size=9*1024*1024, header=new Uint8Array([0xec,0x10,0x90,0x00,0x00]);
                  dt.items.add(new File([new Uint8Array(clip),header,new Uint8Array(size)],'fixture.webm',{type:'video/webm'}));
                  return dt;
                }""", {"png": list(png), "clip": list(clip)})
                edit.first.dispatch_event("drop", {"dataTransfer": transfer})
                attach = page.get_by_role("button", name="Attach to message", exact=True)
                if attach.count(): attach.click()
                try:
                    page.locator("[data-local-video-card]").first.wait_for(state="visible", timeout=30000)
                except Exception:
                    print("Fixture UI:", ascii(page.locator("body").inner_text()[-2200:]),flush=True)
                    print("Fixture diagnostics:", ascii(issues[-8:]), "inputs",
                          page.locator("input[type=file]").evaluate_all("(xs)=>xs.map(x=>[x.accept,x.multiple,x.outerHTML.slice(0,260)])"),
                          "editors",edit.evaluate_all("(xs)=>xs.map(x=>x.outerHTML.slice(0,170))"),flush=True)
                    raise
                edit.first.press("Enter")
                page.get_by_text("Fixture delivery acknowledged.", exact=False).last.wait_for(timeout=60000)
                transmitted = [c for c in calls if c["images"] and c["prompt"]]
                assert transmitted, [(len(c["images"]), c["timeline"], c["prompt"]) for c in calls]
                req = transmitted[-1]
                assert req["images"][0]["digest"] == hashlib.sha256(png).hexdigest()
                assert len(req["images"]) >= 2 and req["timeline"], req
                sequence = [c for image in req["images"][1:] for c in image["colors"]]
                assert list(dict.fromkeys(sequence)) == [0, 1, 2] and sequence == sorted(sequence), sequence
                assert req["policy"] and req["effort"] == ("xhigh" if "--student" in sys.argv else "low"), req
                assert "PRIVATE_FIXTURE_MARKER" not in page.locator("body").inner_text()
                edit.first.fill("Fixture follow-up check. Compare the beginning and end of the same clip.")
                edit.first.press("Enter")
                page.get_by_text("Fixture follow-up acknowledged.", exact=False).last.wait_for(timeout=50000)
                follow = [c for c in calls if c["followup"] and c["stream"]][-1]
                assert [a["digest"] for a in req["images"]] == [a["digest"] for a in follow["images"]]
                if source_check:
                    edit.first.fill("Fixture source check. Retrieve the Sunday hours from " + model_url.removesuffix("/v1") + "/fixture-hours")
                    edit.first.press("Enter")
                    page.get_by_text("Fixture verified web result received.", exact=True).last.wait_for(timeout=30000)
                    delivered = [c for c in calls if c["source_verified"]]
                    assert delivered and not any(c["wrong_quote_returned"] for c in delivered)
                if decision_check:
                    edit.first.fill("Fixture decision check. Ask which format I want.")
                    edit.first.press("Enter")
                    try:
                        page.get_by_text("Which fixture format do you want?", exact=True).last.wait_for(timeout=15000)
                    except Exception:
                        print("Decision fixture UI:",ascii(page.locator("body").inner_text()[-750:]),flush=True)
                        for f in profile.glob("projects/*/chats/*.jsonl"):
                            data=[json.loads(l) for l in f.open(encoding="utf-8")]
                            print("Decision fixture record shapes:",[(r["type"],r.get("subtype"),
                              [list(q) for q in r.get("message",{}).get("parts",[])],
                              r.get("promptId"),r.get("systemPayload",{}).get("uiEvent",{}).get("eventName"))
                              for r in data[-15:]],flush=True)
                        raise
                    if not any(c["recovery_instruction"] for c in calls):
                        obs=scratch/"stop-observations.jsonl"
                        print("Isolated Stop metadata:",obs.read_text(encoding="utf-8")[-5900:] if obs.exists() else "no hook",flush=True)
                        print("Isolated decision calls:",[(c["tool_count"],c["decision_request"],c.get("empty_probe_sent"),c["stream"]) for c in calls],flush=True)
                        raise AssertionError("No targeted Stop-hook recovery request reached the recorder.")
                print(json.dumps({"profile": agent_model, "native_delivery": True, "image_inputs": len(req["images"]),
                                  "source_still_identical": True, "timeline_received": req["timeline"],
                                  "over_8MiB_input": True, "ordered_red_green_blue": True, "followup_had_same_pixels": True,
                                  "native_thought_hidden": True, "profile_policy_in_prompt": req["policy"],
                                  "verified_fetch_delivered": source_check,
                                  "visible_decision_recovered": decision_check,
                                  "effort_wire": req["effort"], "frame_sheets": req["images"][1:]}, indent=2))
                browser.close()
        except Exception:
            if "page" in locals():
                try: print("Isolated UI:", page.locator("body").inner_text(timeout=2000)[:1500])
                except Exception: pass
            print("Recorder requests:", [(c["stream"],len(c["images"]),c["timeline"]) for c in calls])
            raise
        finally:
            # Kill only this owned test process tree; no active Desktop or model is part of it.
            if proc.poll() is None:
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
            proc.wait(timeout=12)
            recorder.shutdown()
            recorder.server_close()
            console.close()


if __name__ == "__main__":
    main()
