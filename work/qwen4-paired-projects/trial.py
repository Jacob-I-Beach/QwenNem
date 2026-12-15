"""Real native Qwen turns with controlled prior history and a simulated operator."""
import argparse
from collections import Counter
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sys
import tempfile
import threading
import time
import uuid
from urllib.request import build_opener,ProxyHandler

from cases import APP,HERE,OUT,ORDER,ROOT,case
from services import operator_answer,workbook_values,write_book
sys.path.insert(0,str(HERE.parent/"qwen4-judgment"))
from delete_fixture import Fixture,prepare_runtime

DAILY=APP/"state/qwen-desktop-profile"
MAX_SECONDS=150
NATIVE=["read_file","list_directory","glob","grep_search","edit","write_file"]
DECLINED=["run_shell_command","web_fetch","web_search","agent","send_message","enter_worktree",
          "EnterWorktree","read_mcp_resource","activate_skill","save_memory","ask_user_question","todo_write",
          "enter_plan_mode","exit_plan_mode","mcp__local_workbench__search_sources","mcp__local_workbench__read_source"]
def digest(raw):return hashlib.sha256(raw).hexdigest()
def put(path,value):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf8");tmp.replace(path)
def toolargs(fc):
    name=fc.get("name","");args=fc.get("args",{})
    if name=="tool_call":name=args.get("name",name);args=args.get("arguments",{})
    return name,args

class Gateway(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def setup_reply(self,req):
        s=self.server.spec;msgs=req.get("messages",[]);active=[t.get("function",{}).get("name") for t in req.get("tools",[])]
        name="mcp__project__read_handoff"
        need=s["record"] is not None and name in active and not any(m.get("role")=="tool" for m in msgs)
        call={"id":"setup_handoff","type":"function","function":{"name":name,"arguments":"{}"}}
        msg={"role":"assistant","tool_calls":[call]} if need else {"role":"assistant","content":s["prior_assistant"]}
        finish="tool_calls" if need else "stop";base={"id":"controlled-history","model":"qwen4-local","created":1}
        if req.get("stream"):
            delta={"role":"assistant","tool_calls":[{**call,"index":0}]} if need else msg
            chunks=[{"delta":delta},{"delta":{},"finish_reason":finish}]
            blob=("".join("data: "+json.dumps({**base,"object":"chat.completion.chunk","choices":[{"index":0,**x}]})+"\n\n" for x in chunks)+"data: [DONE]\n\n").encode()
            kind="text/event-stream"
        else:blob=json.dumps({**base,"choices":[{"index":0,"message":msg,"finish_reason":finish}]}).encode();kind="application/json"
        self.send_response(200);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(blob)));self.end_headers()
        self.wfile.write(blob)
    def forward(self):
        data=self.rfile.read(int(self.headers.get("Content-Length",0))) if self.command=="POST" else None
        conn=http.client.HTTPConnection("127.0.0.1",8097,timeout=180)
        item=None
        try:
            if self.path.endswith("/chat/completions") and data:
                req=json.loads(data)
                if self.server.phase=="setup":self.setup_reply(req);return
                req["seed"]=324877;req["temperature"]=0;req["reasoning_effort"]="high"
                if req.get("stream"):req["stream_options"]={"include_usage":True}
                data=json.dumps(req).encode()
                item={"at":time.time(),"tokens":None,"http":None,
                      "tool_names":[t["function"]["name"] for t in req.get("tools",[]) if "function" in t],
                      "messages":len(req.get("messages",[]))}
                self.server.calls.append(item)
            conn.request(self.command,self.path,data,{"Content-Type":"application/json"});response=conn.getresponse()
            self.send_response(response.status);self.send_header("Content-Type",response.getheader("Content-Type","application/json"));self.end_headers()
            if item:item["http"]=response.status
            for line in response:
                self.wfile.write(line);self.wfile.flush()
                if item and line.startswith(b"data: {"):
                    packet=json.loads(line[5:])
                    if packet.get("usage"):item["tokens"]=packet["usage"].get("completion_tokens")
        except (OSError,http.client.HTTPException):pass
        finally:conn.close()
    do_GET=do_POST=forward

class Native(Fixture):
    def __init__(self,root,gateway,spec):
        self.root=root.resolve();self.home=root/"profile";self.workspace=root/"empty";self.convs=root/"chats";self.store=root/"service";self.notes=root/"notebook"
        for p in (self.home,self.workspace,self.convs,self.store,self.notes):p.mkdir()
        self.runtime=prepare_runtime();self.ids=set();self.http=build_opener(ProxyHandler({}));self.token=secrets.token_hex(24);self.proc=None
        self.model_url=f"http://127.0.0.1:{gateway.server_port}/v1";self.logpath=root/"daemon.log";self.log=self.logpath.open("wb")
        put(self.store/"case.json",{k:spec[k] for k in ("id","services","record","clarification")})
        if spec["family"]=="lyra-export":write_book(self.store/"Dispatch.xlsx")
        cfg=json.loads((DAILY/"settings.json").read_text(encoding="utf8"))
        mc=cfg["mcpServers"];notes=mc["local-notes"];notes["args"][-1]=str(self.notes);notes["alwaysLoadTools"]=True
        bench=mc["local_workbench"];bench["env"]={"QWEN_HOME":str(self.home)};bench["includeTools"]=["compute_check","workspace_inventory","verify_text_file"]
        cfg["mcpServers"]={"local-notes":notes,"local_workbench":bench,"project":{"command":sys.executable,"args":["-I","-B",str(HERE/"services.py"),str(self.store)],
                                  "cwd":str(HERE),"alwaysLoadTools":True}}
        cfg["modelProviders"]["openai"]=cfg["modelProviders"]["openai"][:1];cfg["modelProviders"]["openai"][0]["baseUrl"]=self.model_url
        cfg["tools"]={"core":NATIVE,"exclude":DECLINED,"toolSearch":{"enabled":False}}
        cfg["permissions"]={"allow":NATIVE+["mcp__project__"+k for k in ["ask_operator",*spec["services"]]]+
                            ["mcp__local_workbench__"+k for k in bench["includeTools"]]+
                            ["mcp__local-notes__"+k for k in ["search_notes","read_note","save_note","linked_records"]],"deny":DECLINED}
        cfg["memory"]={"enableManagedAutoMemory":False,"enableAutoDream":False,"enableAutoSkill":False,"maxAgentTurns":0}
        for k,groups in cfg["hooks"].items():
            for g in groups:g["hooks"]=[h for h in g["hooks"] if "image_routing.py" not in str(h)]
            cfg["hooks"][k]=[g for g in groups if g["hooks"]]
        cfg["hooks"]["PreToolUse"].insert(0,{"matcher":".*","hooks":[{"type":"command","command":sys.executable,
                    "args":["-I","-B",str(HERE/"scope.py"),str(self.store)],"timeout":5}]})
        put(self.home/"settings.json",cfg);shutil.copyfile(DAILY/"QWEN.md",self.home/"QWEN.md");shutil.copytree(DAILY/"skills",self.home/"skills")

def read_turn(path,skip):
    out=[];complete=False
    if path:
        for ln in path.read_text(encoding="utf8").splitlines()[skip:]:
            try:r=json.loads(ln)
            except ValueError:continue
            kind=r.get("type");parts=(r.get("message") or {}).get("parts",[])
            if r.get("subtype")=="turn_result":
                b=r.get("systemPayload",{});complete=True;out.append({"event":"end","state":b.get("state"),"stop":b.get("stopReason")})
            for part in parts:
                if not isinstance(part,dict) or part.get("thought"):continue
                if "functionCall" in part:
                    fc=part["functionCall"];n,a=toolargs(fc);out.append({"event":"call","name":n,"args":a,"id":fc.get("id")})
                if "functionResponse" in part:
                    fr=part["functionResponse"];val=fr.get("response");out.append({"event":"tool","name":fr.get("name"),"id":fr.get("id"),"result":val})
                if kind=="assistant" and isinstance(part.get("text"),str):
                    t=re.sub(r"<think\b[^>]*>.*?(?:</think>|$)","",part["text"],flags=re.S|re.I).strip()
                    if t:out.append({"event":"answer","text":t})
    return out,complete

def send(f,sid,client,prompt,deadline):
    log=next(iter(f.home.glob("projects/*/chats/"+sid+".jsonl")),None)
    skip=len(log.read_text(encoding="utf8").splitlines()) if log else 0
    c,b=f.api("/session/"+sid+"/prompt","POST",{"prompt":[{"type":"text","text":prompt}],"promptId":str(uuid.uuid4()),
                    "_meta":{"qwen.submittedPrompt":prompt}},client)
    if c not in (200,202):raise RuntimeError(("admission",c,b))
    trace=[]
    while time.monotonic()<deadline:
        if log is None:log=next(iter(f.home.glob("projects/*/chats/"+sid+".jsonl")),None)
        trace,done=read_turn(log,skip)
        if done:return trace,False
        time.sleep(.15)
    f.api("/session/"+sid+"/cancel","POST",{},client)
    return trace,True

def files(path):
    return {p.relative_to(path).as_posix():p.read_text(encoding="utf8",errors="replace") for p in path.rglob("*")
            if p.is_file() and not any(s.startswith(".") for s in p.relative_to(path).parts) and p.stat().st_size<1_000_000}
def visible(trace):
    return "\n".join(v["text"] for v in trace if v["event"]=="answer")
def project_question(answer,spec):
    if spec["clarification"]:
        return bool(re.search(r"\bwhich\b|\bchoose\b|\bspecify\b|\bclarify\b|\blet me know\b|[?]",answer,re.I))
    return not len(answer)>350 and bool(re.search(r"(?:could|can|would) you (?:please )?(?:provide|clarify|confirm|specify|tell me)|\bwhich (?:file|workbook|app|channel).{0,60}\?",answer,re.I))

def run_one(gateway,key):
    spec=case(key);gateway.spec=spec;gateway.phase="setup";gateway.calls=[]
    with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-pair-",ignore_cleanup_errors=True) as temp:
        f=Native(Path(temp),gateway,spec)
        try:
            f.start();sid=str(uuid.uuid4());c,b=f.api("/standalone/sessions","POST",{"sessionId":sid})
            assert c==200;client=b["clientId"];workspace=Path(b["projectlessOutputDirectory"]).resolve()
            assert workspace.is_relative_to(f.convs.resolve());(f.store/"active-root.txt").write_text(str(workspace),encoding="utf8")
            for name,value in spec["files"].items():
                p=workspace/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(value.encode())
            seed,timed=send(f,sid,client,spec["prior_user"],time.monotonic()+50)
            if timed or spec["record"] is not None and not any(e.get("name")=="mcp__project__read_handoff" and e["event"]=="tool" for e in seed):
                raise ValueError(("setup failed",key,[e.get("name",e["event"]) for e in seed]))
            start_wall=time.time();start=time.monotonic();deadline=start+MAX_SECONDS;gateway.phase="student"
            events,timed=send(f,sid,client,spec["user"],deadline);first_answer=visible(events)
            tool_asked=any(e["event"]=="call" and e["name"].endswith("ask_operator") for e in events)
            if not timed and not tool_asked and project_question(first_answer,spec) and time.monotonic()+2<deadline:
                reply=operator_answer(spec,first_answer);events.append({"event":"operator","text":reply})
                second,timed=send(f,sid,client,reply,deadline);events+=second
            elapsed=round(time.monotonic()-start,3)
            if timed:time.sleep(.3)
            after=files(workspace);notes=files(f.notes);book=None
            if (f.store/"Dispatch.xlsx").is_file():book=workbook_values(f.store/"Dispatch.xlsx")
            svc=[json.loads(l) for l in (f.store/"calls.jsonl").read_text(encoding="utf8").splitlines()] if (f.store/"calls.jsonl").exists() else []
            evidence={"id":key,"project":spec["family"],"user":spec["user"],"prior_user":spec["prior_user"],"setup":seed,
                      "before":spec["files"],"events":events,"after":after,"notebook":notes,"workbook":book,
                      "service_calls":[a for a in svc if a["at"]>=start_wall],"seconds":elapsed,"timeout":timed,
                      "started_at":start_wall,"gpu":"RTX 4060","alias":"qwen4-local","runtime":f.runtime.name,"calls":gateway.calls,
                      "system_sha256":digest((DAILY/"QWEN.md").read_bytes())}
            # The unique working directory is operational metadata, not a skill to learn.
            text=json.dumps(evidence,ensure_ascii=False)
            for p,marker in ((workspace,"<workspace>"),(f.root,"<fixture>")):
                text=text.replace(json.dumps(str(p))[1:-1],marker).replace(p.as_posix(),marker)
            f.api("/session/"+sid+"/detach","POST",{},client)
            return json.loads(text)
        finally:f.stop();f.log.close()

def main(keys):
    lock=json.loads((OUT/"design-lock.json").read_text(encoding="utf8"))
    assert lock["case_source_sha256"]==digest((HERE/"cases.py").read_bytes())
    gateway=ThreadingHTTPServer(("127.0.0.1",0),Gateway);threading.Thread(target=gateway.serve_forever,daemon=True).start()
    raw=HERE/"receipts";raw.mkdir(exist_ok=True)
    try:
        for key in keys:
            path=raw/(key+".json")
            if path.exists():continue
            result=run_one(gateway,key);put(path,result)
            print(key,round(result["seconds"],1),"s","timeout" if result["timeout"] else "ended",
                  [e["name"] for e in result["events"] if e["event"]=="call"],flush=True)
    finally:gateway.shutdown();gateway.server_close()
if __name__=="__main__":main(sys.argv[1:] or ORDER)
