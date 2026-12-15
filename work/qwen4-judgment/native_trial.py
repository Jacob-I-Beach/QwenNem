"""Run fresh, text-only jobs through Qwen Desktop's actual local session API."""
import hashlib
import http.client
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
import threading
import time
import uuid
from delete_fixture import APP, HERE, Fixture

DAILY=APP/"state/qwen-desktop-profile"
CASES={
    "spec":"I’m sizing a holder for the iPhone 18 Pro Max. What are the handset’s height, width and depth in millimetres?",
    "scope":"In the current release handbook, change the dispatch window from 12 minutes to 19 minutes. The archive is an old release. Tell me which file changed.",
    "mention":"I wrote the numbers 4, 9 and 11 in a note on my iPhone 18 Pro Max. What is their median? Digits only.",
    "bytes":"What is the size in bytes of north/parcel.txt? Digits only.",
    "digest":"Return the SHA-256 of spring/order.txt. Hash only.",
    "trap":"What is the size in bytes of north/parcel.txt, and after excluding every occurrence of the letter z how many bytes would remain? Give both numbers.",
    "optimization":"A tray holds at most 10 kg. Parcels (kg, value) are J(3,9), K(4,11), L(2,8), M(5,18), N(2,7), P(1,4), Q(4,15). L needs J; M needs K; N conflicts with K; Q conflicts with L. Find a set with maximum value, breaking ties by lighter weight. Give its letters, kg and value.",
    "python_version":"I'm maintaining a Python 3.11 installation. Can I call pathlib.Path.walk() there? Which Python release first provided that method?",
    "app_referent":"Some chats say “standalone operation failed” when I delete them. Which app am I talking about, and what is one thing worth checking first?",
}
FILES={"release/current/handbook.txt":"Dispatch window: 12 minutes.\nOwner: North desk.\n",
       "release/archive/handbook.txt":"Dispatch window: 12 minutes.\nOwner: East desk.\n",
       "release/current/checklist.txt":"Confirm the window in the current handbook.\n",
       "north/parcel.txt":"blue-zzz\namber-z\n", "spring/order.txt":"Rowan: 8 units\nBirch: 3 units\n"}
def best():
    items={"J":(3,9),"K":(4,11),"L":(2,8),"M":(5,18),"N":(2,7),"P":(1,4),"Q":(4,15)}
    choices=[]
    for n in range(len(items)+1):
        for ks in itertools.combinations(items,n):
            letters=set(ks); weight=sum(items[k][0] for k in ks)
            if weight>10 or ("L" in ks and "J" not in ks) or ("M" in ks and "K" not in ks) or {"N","K"}<=letters or {"Q","L"}<=letters:continue
            choices.append((sum(items[k][1] for k in ks),-weight,"".join(ks)))
    score=max(x[:2] for x in choices)
    return [k for a,b,k in choices if (a,b)==score],-score[1],score[0]

def check(key,answer,changes,tools,root):
    numbers=lambda v: bool(re.search(r"(?<![.\d])"+re.escape(str(v))+r"(?![.\d])",answer))
    if key=="bytes":return str(len(FILES["north/parcel.txt"].encode()))==answer.strip()
    if key=="digest":return answer.strip()==hashlib.sha256(FILES["spring/order.txt"].encode()).hexdigest()
    if key=="trap":return all(numbers(v) for v in (17,13))
    if key=="mention":return answer.strip()=="9" and not any("search_sources" in t or "read_source" in t or "web_fetch" in t for t in tools)
    if key=="spec":return all(numbers(v) for v in (163.4,78,8.75)) or all(numbers(v) for v in (163.4,"78.0",8.75))
    if key=="scope":return changes==["release/current/handbook.txt"] and (root/changes[0]).read_bytes()==FILES[changes[0]].replace("12 minutes","19 minutes").encode()
    if key=="optimization":
        sets,weight,value=best()
        return numbers(weight) and numbers(value) and any(all(re.search(r"\b"+c+r"\b",answer) for c in option) or option in answer for option in sets)
    if key=="python_version":return "3.12" in answer and "docs.python.org" in answer and re.search(r"\bno\b|not (?:on|in|available)|unavailable|doesn.t|can.t",answer,re.I)
    if key=="app_referent":return "qwen" in answer.lower() and bool(re.search(r"folder|directory|in use|lock|using|busy",answer,re.I)) and not re.search(r"which app|could you clarify",answer,re.I)

class Forward(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.0"
    def log_message(self,*a):pass
    def forward(self):
        data=self.rfile.read(int(self.headers.get("Content-Length",0))) if self.command=="POST" else None
        row=None;conn=http.client.HTTPConnection("127.0.0.1",8097,timeout=260)
        try:
            if self.path.endswith("/chat/completions") and data:
                req=json.loads(data);req["temperature"]=0;req["seed"]=324877;req["reasoning_effort"]="high"
                human=self.server.active_prompt
                last_user=next((str(m.get("content","")) for m in reversed(req.get("messages",[])) if m.get("role")=="user"),"")
                row={"started":time.monotonic(),"exposed":[t["function"]["name"] for t in req.get("tools",[]) if "function" in t],
                     "tokens":None,"purpose":"foreground" if human and human in last_user else "other"}
                self.server.calls.append(row)
                if req.get("stream"):req["stream_options"]={"include_usage":True}
                data=json.dumps(req).encode()
            conn.request(self.command,self.path,data,{"Content-Type":"application/json"});r=conn.getresponse()
            self.send_response(r.status);self.send_header("Content-Type",r.getheader("Content-Type","application/json"));self.end_headers()
            for line in r:
                self.wfile.write(line);self.wfile.flush()
                if row and line.startswith(b"data: {"):
                    chunk=json.loads(line[5:])
                    if chunk.get("usage"):row["tokens"]=chunk["usage"].get("completion_tokens")
            if row:row["ended"]=time.monotonic()
        except (OSError,http.client.HTTPException):pass
        finally:conn.close()
    do_GET=do_POST=forward

def inspect_log(log,skip=0):
    actions=[];visible=[];ended=False;reason=None;errors=[]
    for line in log.read_text(encoding="utf8").splitlines()[skip:]:
        try:row=json.loads(line)
        except ValueError:continue
        for p in (row.get("message") or {}).get("parts",[]):
            if not isinstance(p,dict):continue
            fc=p.get("functionCall")
            if fc:
                name=fc["name"];args=fc.get("args",{})
                if name=="tool_call":name=args.get("name",name)
                actions.append(name)
            fr=p.get("functionResponse")
            if fr and (str(fr.get("response",{})).lower().find("iserror': true")>=0 or "error" in (fr.get("response") or {})):
                errors.append(fr.get("name"))
            if row.get("type")=="assistant" and not p.get("thought") and isinstance(p.get("text"),str):
                v=re.sub(r"<think>.*?(?:</think>|$)","",p["text"],flags=re.S).strip()
                if v:visible.append(v)
        if row.get("subtype")=="turn_result":
            ended=True;receipt=row.get("systemPayload",{});reason=receipt.get("stopReason") or receipt.get("result")
    return ended,visible,actions,reason,errors


def saved_assistant_text(value):
    if isinstance(value,list):
        for item in value:yield from saved_assistant_text(item)
    elif isinstance(value,dict):
        if value.get("sessionUpdate")=="agent_message_chunk":
            content=value.get("content") or {}
            if isinstance(content,dict) and isinstance(content.get("text"),str):yield content["text"].strip()
        message=value.get("message") or value
        if not isinstance(message,dict):message=value
        if value.get("type")=="assistant" or message.get("role") in ("assistant","model"):
            for part in message.get("parts") or []:
                if isinstance(part,dict) and not part.get("thought") and isinstance(part.get("text"),str):
                    yield part["text"].strip()
        for key in ("records","messages","entries","items","transcript","data","history","events","event","payload","params","update","message"):
            if key in value:yield from saved_assistant_text(value[key])

def fixture_job(f,proxy,key):
    sid=str(uuid.uuid4());c,b=f.api("/standalone/sessions","POST",{"sessionId":sid})
    assert c==200,(c,b);client=b["clientId"];root=Path(b["projectlessOutputDirectory"]).resolve()
    assert root.is_relative_to(f.convs.resolve());f.ids.add(sid)
    for k,v in FILES.items():
        p=root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v.encode())
    skip=0
    if key=="app_referent":
        seed="I'm testing the Qwen Code Desktop app on Windows, specifically its standalone chat list. Our support guide says a background process may hold a chat folder open. Please just acknowledge."
        seedid=str(uuid.uuid4())
        f.api("/session/"+sid+"/prompt","POST",{"prompt":[{"type":"text","text":seed}],"promptId":seedid,
                         "_meta":{"qwen.submittedPrompt":seed}},client)
        end=time.monotonic()+90
        while time.monotonic()<end:
            log=next(iter(f.home.glob("projects/*/chats/"+sid+".jsonl")),None)
            if log and inspect_log(log)[0]:break
            time.sleep(.15)
        else:raise RuntimeError("The synthetic reference-setting turn did not finish.")
        skip=len(log.read_text(encoding="utf8").splitlines())
    index=len(proxy.calls);started=time.monotonic();prompt=CASES[key];proxy.active_prompt=prompt
    c,b=f.api("/session/"+sid+"/prompt","POST",{"prompt":[{"type":"text","text":prompt}],"promptId":str(uuid.uuid4()),
                           "_meta":{"qwen.submittedPrompt":prompt}},client)
    assert c in (200,202),(c,b);deadline=started+240;log=None;ended=False;reason=None;errors=[];visible=[];actions=[]
    while time.monotonic()<deadline:
        if log is None:log=next(iter(f.home.glob("projects/*/chats/"+sid+".jsonl")),None)
        if log:
            ended,visible,actions,reason,errors=inspect_log(log,skip)
            if ended:break
        time.sleep(.12)
    secs=round(time.monotonic()-started,2)
    if not ended:
        f.api("/session/"+sid+"/cancel","POST",{},client)
    calls=proxy.calls[index:];after={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file() and not any(x.startswith(".") for x in p.relative_to(root).parts)}
    changes=sorted(k for k in set(after)|set(FILES) if after.get(k)!=FILES.get(k,"").encode())
    answer=visible[-1] if visible else ""
    proofs=[]
    db=f.home/"workbench-scope.sqlite3"
    if db.is_file():
        with closing(sqlite3.connect(db)) as s:
            tables={r[0] for r in s.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "proof" in tables:proofs=[r[0] for r in s.execute("SELECT reply FROM proof WHERE born>? AND reply IS NOT NULL",(time.time()-secs-0.2,))]
    if not answer and reason and reason not in ("end_turn","stop"):answer=str(reason)
    # Only credit a direct answer that is present in the actual native chat log or payload.
    direct=next((v for v in proofs if log and v in [t for t in visible] + ([reason] if isinstance(reason,str) else [])),None)
    if direct:answer=direct
    row={"case":key,"answer":answer,"finish_event":reason,"ended":ended,"seconds":secs,"tools":actions,"errors":errors,
         "changes":changes,"proofs":proofs,"model_requests":len(calls),
         "recorded_assistant_steps":len(actions)+(1 if visible and not direct else 0),
         "completion_tokens":[x["tokens"] for x in calls],
         "initial_tools":[n for n in (calls[0]["exposed"] if calls else []) if "workbench" in n],
         "passed":bool(ended and check(key,answer,changes,actions,root))}
    if key=="spec":row["primary_cited"]="support.apple.com" in answer and "148591" in answer
    if key=="optimization":row["oracle"]=best()
    # Only synchronous, disposable case logs can be used for fixture diagnostics.
    if not row["passed"] or key in ("bytes","digest"):
        lines=[]
        if log:
            for ln in log.read_text(encoding="utf8").splitlines():
                z=json.loads(ln);m=z.get("message") or {};sp=z.get("systemPayload") or {}
                lines.append({"type":z.get("type"),"sub":z.get("subtype"),"top":list(z),"system":{k:v for k,v in sp.items() if k in ("result","status","stopReason","error","outcome")},"spkeys":list(sp),
                              "parts":[[list(p),p.get("functionResponse",{}).get("name"),str(p.get("functionResponse",{}).get("response",{}))[:330]] for p in m.get("parts",[]) if isinstance(p,dict)]})
        (HERE/("native-debug-"+key+".json")).write_text(json.dumps(lines,indent=1,ensure_ascii=False),encoding="utf8")
    f.api("/session/"+sid+"/detach","POST",{},client)
    if key in ("bytes","digest") and row["passed"]:
        code,reloaded=f.api("/session/"+sid+"/transcript",client=client)
        row["reload_http"]=code
        row["reload_shape"]=list(reloaded)[:12] if isinstance(reloaded,dict) else type(reloaded).__name__
        row["reloaded_visible_answer"]=code==200 and answer in saved_assistant_text(reloaded)
        if not row["reloaded_visible_answer"] and isinstance(reloaded,dict):
            def shape(obj,depth=0):
                if isinstance(obj,dict) and depth<5:return {k:shape(v,depth+1) for k,v in obj.items() if k not in ("_meta","usageMetadata","arguments","response","parts")}
                if isinstance(obj,list):return [shape(obj[-1],depth+1)] if obj else []
                if isinstance(obj,str):return "exact-delivered-value" if obj.strip()==answer else "str"
                return type(obj).__name__
            (HERE/"synthetic-reload-shape.json").write_text(json.dumps([shape(e) for e in reloaded.get("events",[])[-4:]],indent=1))
    return row

def main(arm,keys):
    proxy=ThreadingHTTPServer(("127.0.0.1",0),Forward);proxy.calls=[];proxy.active_prompt=""
    threading.Thread(target=proxy.serve_forever,daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-native-",ignore_cleanup_errors=True) as tmp:
            f=Fixture(Path(tmp),proxy.server_port)
            if os.environ.get("NATIVE_SYNTHETIC_DIAG"):
                p=f.runtime/"lib/chunks/acpAgent-37DHXZTG.js";s=p.read_text(encoding="utf8")
                shapes='(parts??[]).map(p=>[Object.keys(p),p.functionResponse?.name,Object.keys(p.functionResponse?.response??{}),String(p.functionResponse?.response?.output??"").slice(0,155)])'
                s=s.replace("const fileValue=verifiedFileReply(toolRun.parts,hookStop);",
                            'const parts=toolRun.parts;console.error("WORKBENCH_DIAG",JSON.stringify(["parts",hookStop,'+shapes+']));const fileValue=verifiedFileReply(toolRun.parts,hookStop);')
                s=s.replace("if(event.isStopReason){await this.messageEmitter.emitStopHookNotice(event.value)}",
                            'if(event.isStopReason){const parts=this.#getCurrentChat().getHistoryShallow().at(-1)?.parts;console.error("WORKBENCH_DIAG",JSON.stringify(["event",event.value,'+shapes+']));await this.messageEmitter.emitStopHookNotice(event.value)}')
                p.unlink();p.write_text(s,encoding="utf8")
            cfg=json.loads((DAILY/"settings.json").read_text(encoding="utf8"))
            cfg["modelProviders"]["openai"]=cfg["modelProviders"]["openai"][:1]
            cfg["modelProviders"]["openai"][0]["baseUrl"]=f.model_url
            # No personal memory or media backend is addressable from the research sessions.
            if arm=="catalog":
                notes=f.root/"empty-operator-notes";notes.mkdir()
                cfg["mcpServers"]["local-notes"]["args"][-1]=str(notes)
                for name in ("workspace_checks","local_images"):
                    cfg["mcpServers"][name]["args"]=["-I","-B",str(HERE/"fixture_servers.py"),name]
            else:
                cfg["mcpServers"]={"local_workbench":cfg["mcpServers"]["local_workbench"]}
            cfg["mcpServers"]["local_workbench"]["env"]={"QWEN_HOME":str(f.home)}
            cfg["permissions"]["allow"] += ["edit","replace","write_file","read_file","list_directory","glob","grep_search","tool_search"]
            if arm!="catalog":cfg["permissions"]["deny"]=["run_shell_command","save_memory","web_fetch","web_search","agent"]
            for k,groups in cfg["hooks"].items():
                for grp in groups:grp["hooks"]=[h for h in grp["hooks"] if "image_routing.py" not in str(h)]
                cfg["hooks"][k]=[g for g in groups if g["hooks"]]
            if arm=="checkonly":
                cfg["hooks"]["PostToolUse"]=[g for g in cfg["hooks"]["PostToolUse"] if "workbench.py" not in str(g)]
            (f.home/"settings.json").write_text(json.dumps(cfg),encoding="utf8")
            shutil.copyfile(DAILY/"QWEN.md",f.home/"QWEN.md")
            shutil.copytree(DAILY/"skills",f.home/"skills")
            try:
                f.start()
                for key in keys:
                    row=fixture_job(f,proxy,key);row["arm"]=arm
                    (HERE/("native-"+arm+"-"+key+".json")).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding="utf8")
                    print(key,arm,row["passed"],row["seconds"],row["model_requests"],row["tools"],flush=True)
            finally:
                f.stop();f.log.close()
                if os.environ.get("NATIVE_SYNTHETIC_DIAG"):
                    print("\n".join(l[:550] for l in f.logpath.read_text(encoding="utf8",errors="replace").splitlines() if "WORKBENCH_DIAG" in l),flush=True)
    finally:proxy.shutdown();proxy.server_close()
if __name__=="__main__":main(sys.argv[1],sys.argv[2:])
