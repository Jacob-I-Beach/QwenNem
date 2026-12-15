"""Run the native ACP tool loop with a text-only renderer stub and a local recorder."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import secrets
import sqlite3
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib.request import Request,urlopen

from playwright.sync_api import sync_playwright

WORK=Path(__file__).resolve().parent
ROOT=WORK.parents[1];APP=ROOT/"outputs/Qwen4-local";IM=ROOT/"outputs/Local-image-models"
sys.path.insert(0,str(APP/"tools"))
from desktop_runtime import prepare_runtime

PROMPTS={"simple":"Generate a photorealistic image of a blue cube.",
         "mixed":"Generate a photorealistic image of a green prism, then explain the composition.",
         "picker":"Make an image of a small kite."}
markers={"simple":"blue cube","mixed":"green prism","picker":"small kite"}
tool="mcp__local_images__generate"


class Recorder(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,data,mime):
        self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)));self.end_headers()
        try:self.wfile.write(data)
        except (BrokenPipeError,ConnectionError):pass
    def do_GET(self):self.reply(b'{"data":[{"id":"qwen4-local","object":"model"}]}',"application/json")
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])));msgs=req.get("messages",[]);key=None;start=-1
        for i,m in enumerate(msgs):
            if m.get("role")=="user":
                for label,tag in markers.items():
                    if tag in str(m.get("content","")).lower():key,start=label,i
        available={t.get("function",{}).get("name") for t in req.get("tools",[])}
        selected=None;visible="Fixture response."
        if req.get("stream") and key and tool in available:
            past=any(m.get("role")=="tool" for m in msgs[start+1:])
            self.server.calls.append((key,past))
            if not past:
                selected={"id":"image_fixture_"+key,"type":"function","function":{"name":tool,
                          "arguments":json.dumps({"prompt":PROMPTS[key]})}}
            else:visible="Requested composition explanation." if key=="mixed" else "Unneeded follow-up inference."
        base={"id":"chatcmpl-fixture","created":1,"model":"qwen4-local"}
        if req.get("stream"):
            chunks=[{"delta":{"role":"assistant","tool_calls":[{"index":0,**selected}]}},{"delta":{},"finish_reason":"tool_calls"}] if selected else [
                     {"delta":{"role":"assistant","content":visible}},{"delta":{},"finish_reason":"stop"}]
            data="".join("data: "+json.dumps({**base,"object":"chat.completion.chunk","choices":[{"index":0,**c}]})+"\n\n" for c in chunks)+"data: [DONE]\n\n"
            self.reply(data.encode(),"text/event-stream")
        else:self.reply(json.dumps({**base,"choices":[{"index":0,"message":{"role":"assistant","content":visible},"finish_reason":"stop"}]}).encode(),"application/json")


def main():
    rt=prepare_runtime()
    with tempfile.TemporaryDirectory(dir=WORK,prefix="text-receipt-",ignore_cleanup_errors=True) as d:
        root=Path(d);home=root/"profile";home.mkdir();workspace=root/"workspace";workspace.mkdir();db=root/"sandbox.sqlite3"
        hook=root/"hook.py"
        hook.write_text("""import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from image_routing import route_hook
event=json.load(sys.stdin);out=route_hook(event,Path(sys.argv[2]))
with open(sys.argv[3],'a') as f:f.write(json.dumps([event.get('hook_event_name'),event.get('tool_name'),bool(event.get('submitted_prompt')),out.get('continue'),out.get('stopReason')])+'\\n')
print(json.dumps(out))
""",encoding="utf8")
        server=root/"mock_render.py"
        server.write_text("""import sys,json,types
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import image_mcp as im
from image_mcp import ImageChat
def fake(model,prompt,name,seed,width,height,**kw):
 assert kw['warm_text'] is False
 return {'resolution':[width,height],'seed':seed,'wall_s_including_model_load':0.0,'sha256':'0'*64}
sys.modules['generate']=types.SimpleNamespace(generate=fake)
im.ImageChat=lambda:ImageChat(Path(sys.argv[2]),Path(sys.argv[2]).parent/'unused')
# No app iframe or image bytes are involved in this textual completion test.
im.TOOLS=[{k:v for k,v in im.TOOLS[0].items() if k!='_meta'}]
im.serve()
""",encoding="utf8")
        record=ThreadingHTTPServer(("127.0.0.1",0),Recorder);record.calls=[];threading.Thread(target=record.serve_forever,daemon=True).start()
        model_url=f"http://127.0.0.1:{record.server_port}/v1";configured=APP/"state/qwen-desktop-profile"
        cfg=json.loads((configured/"settings.json").read_text(encoding="utf8"))
        cfg["modelProviders"]["openai"]=[cfg["modelProviders"]["openai"][0]];cfg["modelProviders"]["openai"][0]["baseUrl"]=model_url
        cfg["mcpServers"]={"local_images":{"command":sys.executable,"args":["-I","-B",str(server),str(IM),str(db)],"alwaysLoadTools":True}}
        cfg["tools"]={"toolSearch":{"enabled":False},"approvalMode":"yolo"}
        h={"type":"command","command":sys.executable,"args":["-I","-B",str(hook),str(IM),str(db),str(root/"events.jsonl")]}
        cfg["hooks"]={event:[{"hooks":[h],**({"matcher":"^mcp__local_images__generate$"} if event!='UserPromptSubmit' else {})}]
                      for event in ('UserPromptSubmit','PreToolUse','PostToolUse')}
        (home/"settings.json").write_text(json.dumps(cfg),encoding="utf8")
        with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
        token=secrets.token_hex(24);origin=f"http://127.0.0.1:{port}"
        env=dict(os.environ,QWEN_HOME=str(home),QWEN_LOCAL_DESKTOP="1",QWEN_SERVER_TOKEN=token,OPENAI_API_KEY="fixture",
                 OPENAI_MODEL="qwen4-local",OPENAI_BASE_URL=model_url,QWEN_CODE_MODELS_DEV_REFRESH="off",QWEN_CODE_DISABLE_PRECONNECT="1",
                 QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",QWEN_TELEMETRY_ENABLED="false",QWEN_USAGE_STATISTICS_ENABLED="false",
                 NODE_OPTIONS='--require "'+(APP/"tools/loopback-only.cjs").as_posix()+'"')
        env.pop("QWEN_LOCAL_ROUTE_LOG",None)
        proc=subprocess.Popen([str(rt/"node/node.exe"),str(rt/"lib/cli-entry.js"),"serve","--hostname","127.0.0.1",
                               "--port",str(port),"--workspace",str(workspace),"--require-auth","--no-open"],
                              env=env,cwd=workspace,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline=time.monotonic()+35
            while time.monotonic()<deadline:
                try:
                    with urlopen(Request(origin+"/health",headers={'Authorization':'Bearer '+token}),timeout=1):break
                except OSError:time.sleep(.2)
            with sync_playwright() as pw:
                b=pw.chromium.launch(channel="msedge",headless=True);p=b.new_page();p.goto(origin+"/#token="+token)
                ed=p.locator('[contenteditable="true"]:visible,textarea:visible').first;ed.wait_for()
                prior=0
                for key,prompt in PROMPTS.items():
                    ed.fill(prompt);ed.press("Enter");deadline=time.monotonic()+30
                    while time.monotonic()<deadline:
                        rows=[json.loads(l) for f in home.glob("projects/*/chats/*.jsonl") for l in f.open(encoding="utf8")]
                        ends=[r for r in rows if r.get('subtype')=='turn_result']
                        if len(ends)>prior:prior=len(ends);break
                        p.wait_for_timeout(160)
                    stages=[end for s,end in record.calls if s==key]
                    body=p.locator("body").inner_text()
                    rounds_ok=(bool(stages) and stages[0] is False and any(stages[1:])) if key=='mixed' else stages==[False]
                    text={'mixed':'Requested composition explanation.','simple':'Your image is ready in the chat card.','picker':'Choose an image model in the chat card.'}[key]
                    if not rounds_ok or text not in body:
                        print("Fixture failure:",key,stages,ascii(body[-900:]),(root/'events.jsonl').read_text()[-1100:],flush=True)
                        raise AssertionError("Unexpected image completion")
                    with sqlite3.connect(db) as receipts:
                        completed=receipts.execute("SELECT updated FROM jobs WHERE prompt=?",(prompt,)).fetchone()[0]
                    after_ms=max(0,round(ends[-1]["systemPayload"]["endedAt"]-1000*completed))
                    print("PASS",key,len(stages),"main model request(s);",after_ms,
                          "ms from fixture result to end of turn; visible completion; no real image/model used.",flush=True)
                b.close()
        finally:
            if proc.poll() is None:subprocess.run(["taskkill","/PID",str(proc.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            proc.wait(timeout=12);record.shutdown();record.server_close()


if __name__=="__main__":main()
