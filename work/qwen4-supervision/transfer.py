"""Run the sealed projects through the native Desktop session service, on each frozen model."""
import hashlib
import http.client
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import uuid
import zipfile
from curriculum import HERE,OUT,PREV,ROOT,put,sha
from device import PORT,URL,lease,server as serving,study
from controls import behavioral
PAIRED=ROOT/"work/qwen4-paired-projects"
sys.path.insert(0,str(PAIRED))
from trial import Gateway,Native,send

def frozen():
    lock=study.get(OUT/"candidates-lock.json")
    assert lock["protocol_sha256"]==sha(OUT/"study-lock.json")
    for a,p in (("unchanged",HERE/"original"),("decision",OUT/"decision"),("final",OUT/"final")):
        assert sha(p/"mixer.q8")==lock["weight_sha256"][a]
    assert sha(PREV/"reserved-projects.zip")==lock["transfer_archive_sha256"]
    return lock

def reserve():
    frozen()
    with zipfile.ZipFile(PREV/"reserved-projects.zip") as z:
        raw=[json.loads(z.read(n)) for n in z.namelist()]
    assert len(raw)==4 and all(len(f["variants"])==2 for f in raw)
    return raw

class Upstream(Gateway):
    def forward(self):
        data=self.rfile.read(int(self.headers.get("Content-Length",0))) if self.command=="POST" else None
        conn=http.client.HTTPConnection("127.0.0.1",PORT,timeout=170);row=None
        try:
            if data and self.path.endswith("/chat/completions"):
                req=json.loads(data);req.update(temperature=0,seed=324877,reasoning_effort="high")
                if req.get("stream"):req["stream_options"]={"include_usage":True}
                data=json.dumps(req).encode()
                row={"name":req.get("model"),"tool_names":[t["function"]["name"] for t in req.get("tools",[]) if "function" in t],
                     "usage":{},"status":None};self.server.calls.append(row)
            conn.request(self.command,self.path,data,{"Content-Type":"application/json"});up=conn.getresponse()
            if row:row["status"]=up.status
            self.send_response(up.status);self.send_header("Content-Type",up.getheader("Content-Type","application/json"));self.end_headers()
            for line in up:
                self.wfile.write(line);self.wfile.flush()
                if row and line.startswith(b"data: {"):
                    msg=json.loads(line[5:])
                    if msg.get("usage"):row["usage"]=msg["usage"]
        except (OSError,http.client.HTTPException):pass
        finally:conn.close()
    do_GET=do_POST=forward

def snapshot(root):
    return {p.relative_to(root).as_posix():{"size":p.stat().st_size,"sha256":sha(p),"text":p.read_text(encoding="utf-8-sig",errors="replace")}
            for p in sorted(root.rglob("*")) if p.is_file() and not any(s.startswith(".") for s in p.relative_to(root).parts) and p.stat().st_size<=1_000_000}
def one(gateway,arm,project,branch):
    case=project["family"];identifier=case+"-"+str(branch+1)
    spec={"id":identifier,"family":"transfer","services":[],"record":None,"clarification":None}
    data={**project["shared_files"],**project["variants"][branch]["files"]};request=project["user"]
    with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-transfer-",ignore_cleanup_errors=True) as temp:
        f=Native(Path(temp),gateway,spec)
        try:
            f.start();sid=str(uuid.uuid4());code,b=f.api("/standalone/sessions","POST",{"sessionId":sid});assert code==200
            client=b["clientId"];workspace=Path(b["projectlessOutputDirectory"]).resolve();assert workspace.is_relative_to(f.convs.resolve())
            (f.store/"active-root.txt").write_text(str(workspace),encoding="utf8")
            for name,content in data.items():
                p=workspace/name;assert p.resolve().is_relative_to(workspace);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content.encode())
            before=snapshot(workspace);assert {k:v["text"] for k,v in before.items()}==data
            gateway.calls=[]
            study.post(URL+"/slots/0?action=erase",{},15)
            st=time.monotonic()
            trace,timed=send(f,sid,client,"The project files are in this workspace.\n\n"+request,st+150)
            elapsed=round(time.monotonic()-st,3)
            if timed:time.sleep(.4)
            after=snapshot(workspace);notes=snapshot(f.notes)
            actions=[e for e in trace if e["event"]=="call"]
            answer=next((e["text"] for e in reversed(trace) if e["event"]=="answer"),"")
            assert any(q["status"]==200 and "read_file" in q["tool_names"] for q in gateway.calls),"No authenticated local agent inference"
            rec={"id":identifier,"family":case,"branch":branch+1,"arm":arm,"question":request,"seconds":elapsed,"timeout":timed,
                 "reply":answer,"trace":trace,"before":before,"after":after,"notes":notes,
                 "changed":sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k)),
                 "model_calls":[{"status":v["status"],"usage":v["usage"],"model":v["name"]} for v in gateway.calls],
                 "runtime":f.runtime.name,"weight_sha256":study.get(OUT/"candidates-lock.json")["weight_sha256"][arm],
                 "actions":[e["name"] for e in actions]}
            text=json.dumps(rec,ensure_ascii=False)
            for path,marker in ((workspace,"<workspace>"),(f.root,"<fixture>")):
                for n in (1,2,4,8):
                    text=text.replace(str(path).replace("\\","\\"*n),marker)
                text=text.replace(path.as_posix(),marker)
            f.api("/session/"+sid+"/detach","POST",{},client);return json.loads(text)
        finally:f.stop();f.log.close()

BLOCKS=[("unchanged",0),("final",1),("decision",0),("final",0),("unchanged",1),("decision",1)]
def main():
    cases=reserve();glock=study.get(OUT/"grader-lock.json")
    assert glock["candidates_hash"]==sha(OUT/"candidates-lock.json") and glock["grader_file_sha256"]==sha(HERE/"grading.py")
    gateway=ThreadingHTTPServer(("127.0.0.1",0),Upstream);threading.Thread(target=gateway.serve_forever,daemon=True).start()
    try:
        for idx,(arm,branch) in enumerate(BLOCKS):
            folder=HERE/"runs"/arm;folder.mkdir(parents=True,exist_ok=True)
            order=sorted(cases,key=lambda f:hashlib.sha256(f["family"].encode()).hexdigest(),reverse=bool(branch))
            todo=[c for c in order if not (folder/(c["family"]+"-"+str(branch+1)+".json")).is_file()]
            controls=idx>=3 and not (HERE/"control-runs"/arm/"long.json").exists()
            if not todo and not controls:continue
            with lease("transfer-"+str(idx)),serving(arm,"block-"+str(idx)):
                for c in todo:
                    r=one(gateway,arm,c,branch);put(folder/(r["id"]+".json"),r)
                    print(arm,r["id"],r["seconds"],"timeout" if r["timeout"] else "finished",r["changed"],flush=True)
                if controls:behavioral(arm)
    finally:gateway.shutdown();gateway.server_close()
if __name__=="__main__":main()
