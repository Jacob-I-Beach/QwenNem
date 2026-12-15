"""Exercise normal Qwen Desktop discovery in isolation, with scripted or real local responses."""
import http.client
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib.request import build_opener,ProxyHandler
import uuid
from cases import HERE,ROOT,CAT,BASE,CASES,ORDER,OFFICIAL,save,lock,seed_files,h
sys.path.insert(0,str(CAT));sys.path.insert(0,str(CAT/"support.zip"))
sys.path.insert(0,str(ROOT/"work/qwen4-judgment"))
from delete_fixture import Fixture,prepare_runtime
from intent_hint import cue

def text_parts(row):
    return [p for p in (row.get("message") or {}).get("parts",[]) if isinstance(p,dict)]
def trace_for(path):
    events=[];done=False
    if path:
        for line in path.read_text(encoding="utf8").splitlines():
            try:r=json.loads(line)
            except ValueError:continue
            for part in text_parts(r):
                if part.get("thought"):continue
                if "functionCall" in part:
                    c=part["functionCall"];n=c["name"];a=c.get("args") or {}
                    if n=="tool_call":n=a.get("name",n);a=a.get("arguments",{})
                    events.append({"event":"call","name":n,"args":{k:v for k,v in a.items() if k!="scope_ticket"},"id":c.get("id")})
                if "functionResponse" in part:
                    c=part["functionResponse"];v=c.get("response",{})
                    events.append({"event":"tool","name":c.get("name"),"value":v,"id":c.get("id")})
                if r["type"]=="assistant" and isinstance(part.get("text"),str):
                    t=re.sub(r"<think\b[^>]*>.*?(?:</think>|$)","",part["text"],flags=re.I|re.S).strip()
                    if t:events.append({"event":"answer","text":t})
            if r.get("subtype")=="turn_result":done=True
    return events,done

class QuietServer(ThreadingHTTPServer):
    daemon_threads=True
    def handle_error(self,req,addr):
        if not isinstance(sys.exc_info()[1],(BrokenPipeError,ConnectionResetError)):super().handle_error(req,addr)

class Proxy(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def respond(self,data,typ="application/json",status=200):
        self.send_response(status);self.send_header("Content-Type",typ);self.send_header("Content-Length",str(len(data)));self.end_headers()
        try:self.wfile.write(data);self.wfile.flush()
        except OSError:pass
    def do_GET(self):
        self.respond(b'{"object":"list","data":[{"id":"qwen4-local"}]}')
    def scripted(self,req,tools):
        history=[m for m in req["messages"] if m.get("role")=="tool"]
        fn=None;answer="Fixture ready."
        if self.server.case=="discovery":
            desired="mcp__local_desk__summarize_column"
            if history and "12.75" in str(history[-1].get("content")):answer="12.75"
            elif not history:fn=("tool_search",{"query":"CSV group totals summarize column"})
            elif len(history)<=2 and desired not in str(history) and desired not in tools:fn=("tool_search",{"query":"select:"+desired})
            elif len(history)<=3:
                a={"path":"bin-log.csv","operation":"sum","column":"weight","group_by":"group"}
                fn=(desired,a) if desired in tools else ("tool_call",{"name":desired,"arguments":a})
            else:answer="The fixture did not receive a subtotal."
        if fn:
            name,args=fn;call={"id":"fixture_call_"+str(len(history)),"type":"function","function":{"name":name,"arguments":json.dumps(args)}}
            delta={"role":"assistant","tool_calls":[{"index":0,**call}]};message={"role":"assistant","tool_calls":[call]};finish="tool_calls"
        else:delta=message={"role":"assistant","content":answer};finish="stop"
        base={"id":"local-script","model":"qwen4-local","created":1}
        if req.get("stream"):
            packets=({"delta":delta},{"delta":{},"finish_reason":finish})
            b=("".join("data: "+json.dumps({**base,"object":"chat.completion.chunk","choices":[{"index":0,**c}]})+"\n\n" for c in packets)+"data: [DONE]\n\n").encode()
            self.respond(b,"text/event-stream")
        else:self.respond(json.dumps({**base,"choices":[{"index":0,"message":message,"finish_reason":finish}]}).encode())
    def do_POST(self):
        data=self.rfile.read(int(self.headers.get("Content-Length",0)))
        if not self.path.endswith("/chat/completions"):
            self.respond(b'{"error":"unknown fixture path"}',status=404);return
        req=json.loads(data);tools={t["function"]["name"] for t in req.get("tools",[]) if "function" in t}
        blob=json.dumps(req["messages"],ensure_ascii=False)
        entry={"tools":sorted(tools),"tool_schema_chars":len(json.dumps(req.get("tools",[]),ensure_ascii=False,separators=(",",":"))),
               "candidate_prompt_present":"Interpret wording in context" in blob,
               "cue_present":bool(self.server.cue and self.server.cue in blob),
               "usage":{},"status":None}
        self.server.calls.append(entry)
        if self.server.mode=="scripted":
            entry["status"]=200;self.scripted(req,tools);return
        if not self.server.live_authorized:raise RuntimeError("Live inference was not selected.")
        req.update(model="qwen4-local",reasoning_effort="high",temperature=0,seed=324877)
        if req.get("stream"):req["stream_options"]={"include_usage":True}
        conn=http.client.HTTPConnection("127.0.0.1",8097,timeout=165)
        try:
            conn.request("POST","/v1/chat/completions",json.dumps(req).encode(),{"Content-Type":"application/json"})
            up=conn.getresponse();entry["status"]=up.status
            self.send_response(up.status);self.send_header("Content-Type",up.getheader("Content-Type","application/json"));self.end_headers()
            for line in up:
                self.wfile.write(line);self.wfile.flush()
                if line.startswith(b"data: {"):
                    chunk=json.loads(line[5:])
                    if chunk.get("usage"):entry["usage"]=chunk["usage"]
        except (OSError,http.client.HTTPException):pass
        finally:conn.close()

class Daemon(Fixture):
    def __init__(self,root,gateway,arm):
        self.root=root;self.home=root/"profile";self.workspace=root/"landing";self.convs=root/"chats";notes=root/"blank-notes"
        for p in (self.home,self.workspace,self.convs,notes):p.mkdir()
        self.ids=set();self.http=build_opener(ProxyHandler({}));self.token=secrets.token_hex(24);self.proc=None
        self.runtime=prepare_runtime();self.log=(root/"native.log").open("wb");self.gateway=gateway
        self.model_url=f"http://127.0.0.1:{gateway.server_port}/v1"
        profile=BASE if arm=="daily" else CAT/"profile"
        cfg=json.loads((profile/"settings.json").read_text(encoding="utf-8-sig"))
        cfg["modelProviders"]["openai"]=[dict(next(x for x in cfg["modelProviders"]["openai"] if x["id"]=="qwen4-local"),baseUrl=self.model_url)]
        cfg["model"]["name"]="qwen4-local"
        cfg.setdefault("tools",{}).update(core=["read_file","list_directory","glob","grep_search","edit","write_file"],
                exclude=["run_shell_command","web_fetch","web_search","agent","send_message","enter_worktree","save_memory","enter_plan_mode","exit_plan_mode"])
        cfg["memory"]={"enableManagedAutoMemory":False,"enableAutoDream":False,"enableAutoSkill":False,"maxAgentTurns":0}
        cfg["permissions"].setdefault("allow",[]).extend(["tool_search","tool_call","read_file","list_directory","glob","grep_search","edit","write_file"])
        for kind,groups in cfg["hooks"].items():
            for group in groups:group["hooks"]=[hook for hook in group["hooks"] if "image_routing.py" not in str(hook)]
            cfg["hooks"][kind]=[g for g in groups if g["hooks"]]
        cfg["hooks"]["PreToolUse"].insert(0,{"matcher":".*","hooks":[{"type":"command","command":sys.executable,"args":["-I","-B",str(HERE/"test_scope.py"),str(root/"active.txt")],"timeout":5}]})
        for n in ("workspace_checks","local_images"):
            cfg["mcpServers"][n]["args"]=["-I","-B",str(ROOT/"work/qwen4-judgment/fixture_servers.py"),n]
        book=cfg["mcpServers"]["local-notes"]["args"];book[book.index("--directory")+1]=str(notes)
        bench=cfg["mcpServers"]["local_workbench"];bench["args"]=["-I","-B",str(HERE/"frozen_workbench.py")];bench.setdefault("env",{})["QWEN_HOME"]=str(self.home)
        if "local_desk" in cfg["mcpServers"]:cfg["mcpServers"]["local_desk"]["env"]["QWEN_HOME"]=str(self.home)
        save(self.home/"settings.json",cfg);shutil.copyfile(profile/"QWEN.md",self.home/"QWEN.md");shutil.copytree(profile/"skills",self.home/"skills")
    def start(self):
        with socket.socket() as sock:sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        self.url=f"http://127.0.0.1:{port}"
        guard=(ROOT/"outputs/Qwen4-local/tools/loopback-only.cjs").read_text(encoding="utf8")
        old="const allowedPort = port => process.env.QWEN_LOCAL_DESKTOP === '1' || Number(port) === 8097;"
        assert guard.count(old)==1;guard=guard.replace(old,f"const allowedPort = port => [{port},{self.gateway.server_port}].includes(Number(port));")
        guardfile=self.root/"isolated-test.cjs";guardfile.write_text(guard,encoding="utf8")
        env=dict(os.environ,QWEN_HOME=str(self.home),QWEN_CONVERSATIONS_DIR=str(self.convs),QWEN_SERVER_TOKEN=self.token,
                 OPENAI_API_KEY="fixture",OPENAI_MODEL="qwen4-local",OPENAI_BASE_URL=self.model_url,QWEN_TELEMETRY_ENABLED="false",
                 QWEN_CODE_MODELS_DEV_REFRESH="off",QWEN_USAGE_STATISTICS_ENABLED="false",QWEN_CODE_DISABLE_PRECONNECT="1",
                 QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",QWEN_LOCAL_DESKTOP="1",QWEN_LOCAL_ROUTE_LOG=str(self.root/"local-routes.jsonl"),
                 NODE_OPTIONS='--require "'+guardfile.as_posix()+'"')
        self.proc=subprocess.Popen([str(self.runtime/"node/node.exe"),str(self.runtime/"lib/cli-entry.js"),"serve",
                   "--hostname","127.0.0.1","--port",str(port),"--require-auth","--workspace",str(self.workspace),
                   "--conversations-dir",str(self.convs),"--no-open"],cwd=self.workspace,env=env,stdout=self.log,stderr=self.log,creationflags=subprocess.CREATE_NO_WINDOW)
        end=time.monotonic()+35
        while time.monotonic()<end:
            if self.proc.poll() is not None:raise RuntimeError("Disposable native daemon exited.")
            try:
                if self.api("/health")[0]==200:
                    regs=[json.loads(f.read_text(encoding="utf8")) for f in (self.home/"daemon").glob("daemon-*.json")]
                    if any(x["pid"]==self.proc.pid and Path(x["conversationsDir"]).resolve()==self.convs.resolve() for x in regs):return
            except OSError:pass
            time.sleep(.15)
        raise RuntimeError("Disposable native daemon was not ready.")

def tree_hash(directory):
    return {f.relative_to(directory).as_posix():h(f) for f in directory.rglob("*") if f.is_file() and not any(s.startswith(".") for s in f.relative_to(directory).parts)}
def environment_at_boundary():
    import psutil
    op=build_opener(ProxyHandler({}))
    with op.open("http://127.0.0.1:8097/api/stats",timeout=3) as response:
        stats=json.load(response)
    return {"rocket_league_process_present":any((p.info["name"] or "").casefold()=="rocketleague.exe" for p in psutil.process_iter(["name"])),
            "ordinary_model_busy":bool(stats.get("busy"))}
def one(g,arm,key,prompt):
    g.case=key;g.cue=(cue(prompt) or (None,None))[1];g.calls=[]
    with tempfile.TemporaryDirectory(prefix="owned-native-",dir=HERE,ignore_cleanup_errors=True) as tmp:
        root=Path(tmp).resolve();f=Daemon(root,g,arm)
        try:
            f.start();sid=str(uuid.uuid4());code,b=f.api("/standalone/sessions","POST",{"sessionId":sid});assert code==200
            client=b["clientId"];w=Path(b["projectlessOutputDirectory"]).resolve();assert w.is_relative_to(f.convs.resolve()) and w!=f.convs.resolve()
            (root/"active.txt").write_text(str(w),encoding="utf8");seed_files(w);before=tree_hash(w)
            admission={}
            if g.mode=="live":
                t0=time.monotonic();admission=environment_at_boundary()
                while admission["ordinary_model_busy"] and time.monotonic()-t0<90:
                    time.sleep(1);admission=environment_at_boundary()
                admission["waited_before_submission_s"]=round(time.monotonic()-t0,3)
            start=time.monotonic();code,_=f.api("/session/"+sid+"/prompt","POST",{"prompt":[{"type":"text","text":prompt}],
                         "promptId":str(uuid.uuid4()),"_meta":{"qwen.submittedPrompt":prompt}},client);assert code in (200,202)
            log=None;events=[];done=False;asked=False
            while time.monotonic()-start<120:
                if log is None:log=next(iter(f.home.glob("projects/*/chats/"+sid+".jsonl")),None)
                events,done=trace_for(log)
                if done:break
                if any(e["event"]=="call" and e["name"]=="ask_user_question" for e in events):
                    asked=True;break
                time.sleep(.12)
            seconds=time.monotonic()-start
            if not done:f.api("/session/"+sid+"/cancel","POST",{},client)
            after=tree_hash(w)
            result={"arm":arm,"case":key,"prompt":prompt,"mode":g.mode,"seconds":round(seconds,3),"ended":done,"question_pending":asked,
                    "timeout":not done and not asked,"trace":events,"answer":next((e["text"] for e in reversed(events) if e["event"]=="answer"),""),
                    "changed_files":sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k)),
                    "request_metadata":g.calls.copy(),"runtime":f.runtime.name,"admission":admission}
            assert any(c["status"]==200 and c["tools"] for c in g.calls),"No foreground model request recorded."
            f.api("/session/"+sid+"/detach","POST",{},client)
            raw=json.dumps(result,ensure_ascii=False)
            for path,tag in ((w,"<workspace>"),(root,"<fixture>")):
                for k in (8,4,2,1):raw=raw.replace(str(path).replace("\\","\\"*k),tag)
                raw=raw.replace(path.as_posix(),tag)
            return json.loads(raw)
        finally:f.stop();f.log.close()

def run(mode):
    g=QuietServer(("127.0.0.1",0),Proxy);g.mode=mode;g.live_authorized=(mode=="live")
    threading.Thread(target=g.serve_forever,daemon=True).start()
    try:
        if mode=="scripted":
            base=one(g,"daily","menu","Jello, how are you?")
            staged=one(g,"staged","menu","Jello, how are you?")
            discovered=one(g,"staged","discovery","Find the amber group subtotal in bin-log.csv.")
            for key,r in (("script-daily",base),("script-staged",staged),("script-discovery",discovered)):save(HERE/(key+".json"),r)
            meta=lambda r:next(v for v in r["request_metadata"] if v["tools"])
            a,b=meta(base),meta(staged)
            assert b["candidate_prompt_present"] and b["cue_present"] and not a["candidate_prompt_present"]
            assert not any(t.startswith("mcp__local_desk__") for t in b["tools"]) and "tool_search" in b["tools"]
            assert discovered["answer"]=="12.75" and not discovered["changed_files"],[(e["event"],e.get("name"),str(e.get("value",{}))[:170]) for e in discovered["trace"]]
            assert any(e["event"]=="call" and e["name"]=="mcp__local_desk__summarize_column" for e in discovered["trace"])
            result={"scripted_responder":True,"live_model_requests":0,"search_then_native_workspace_call":True,"verified_result":"12.75",
                    "candidate_prompt_delivered":b["candidate_prompt_present"],"greeting_hook_delivered":b["cue_present"],
                    "baseline_initial_tool_count":len(a["tools"]),"candidate_initial_tool_count":len(b["tools"]),
                    "baseline_schema_chars":a["tool_schema_chars"],"candidate_schema_chars":b["tool_schema_chars"],
                    "new_schemas_in_initial_catalog":sum(t.startswith("mcp__local_desk__") for t in b["tools"]),
                    "discovery_actions":[e["name"] for e in discovered["trace"] if e["event"]=="call"]}
            save(CAT/"desktop-wiring.json",result);print(json.dumps(result),flush=True);return
        assert mode=="live";lock()
        assert (CAT/"desktop-wiring.json").is_file() and (CAT/"cpu-checks.json").is_file()
        requests=HERE/"live";requests.mkdir(exist_ok=True)
        for i,key in enumerate(ORDER):
            for arm in (("daily","staged") if i%2==0 else ("staged","daily")):
                dest=requests/(arm+"-"+key+".json")
                if dest.exists():continue
                r=one(g,arm,key,CASES[key]["prompt"]);save(dest,r)
                print(arm,key,r["seconds"],"finished" if r["ended"] else "incomplete",[e["name"] for e in r["trace"] if e["event"]=="call"],flush=True)
    finally:g.shutdown();g.server_close()
if __name__=="__main__":run(sys.argv[1])
