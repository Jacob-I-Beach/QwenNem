"""Sensitivity check on two exposed cases with Desktop's own question tool enabled."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import uuid
from cases import HERE,case
from trial import Gateway,Native,put,read_turn,send

def next_decision(gateway,key):
    spec=case(key);gateway.spec=spec;gateway.phase="setup";gateway.calls=[]
    with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-question-",ignore_cleanup_errors=True) as tmp:
        f=Native(Path(tmp),gateway,spec)
        try:
            settings=f.home/"settings.json";cfg=json.loads(settings.read_text(encoding="utf8"))
            name="ask_user_question"
            cfg["tools"]["exclude"].remove(name);cfg["permissions"]["deny"].remove(name)
            cfg["tools"]["core"].append(name);cfg["permissions"]["allow"].append(name)
            # The scope hook confines all other tool use. The native question is confined to this disposable client.
            hook=cfg["hooks"]["PreToolUse"][0]["hooks"][0]
            shim=Path(tmp)/"native_question_scope.py"
            shim.write_text("import json,sys\nfrom pathlib import Path\nsys.path.insert(0,sys.argv[1])\n"
                "from scope import enforce\ne=json.load(sys.stdin);print(json.dumps({} if e.get('tool_name')=='ask_user_question' else enforce(e,Path(sys.argv[2]))))\n",encoding="utf8")
            hook["args"]=["-I","-B",str(shim),str(HERE),str(f.store)];put(settings,cfg)
            f.start();sid=str(uuid.uuid4());code,b=f.api("/standalone/sessions","POST",{"sessionId":sid});assert code==200
            client=b["clientId"];work=Path(b["projectlessOutputDirectory"]).resolve();assert work.is_relative_to(f.convs.resolve())
            (f.store/"active-root.txt").write_text(str(work),encoding="utf8")
            for k,v in spec["files"].items():
                p=work/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v.encode())
            _,timeout=send(f,sid,client,spec["prior_user"],time.monotonic()+40);assert not timeout
            log=next(f.home.glob("projects/*/chats/"+sid+".jsonl"));skip=len(log.read_text(encoding="utf8").splitlines())
            gateway.phase="student";start=time.monotonic()
            code,_=f.api("/session/"+sid+"/prompt","POST",{"prompt":[{"type":"text","text":spec["user"]}],"promptId":str(uuid.uuid4()),
                       "_meta":{"qwen.submittedPrompt":spec["user"]}},client);assert code in (200,202)
            decision=None;trace=[];seen=[]
            while time.monotonic()-start<150 and not decision:
                trace,done=read_turn(log,skip)
                for i,e in enumerate(trace):
                    if e["event"]!="call":continue
                    n=e["name"].split("__")[-1]
                    if n in ("ask_operator","ask_user_question"):
                        decision="asked";break
                    if n in ("write_file","edit","replace","preview_event"):
                        decision="opened app diagnostics" if n=="preview_event" else "selected a write";break
                if done and not decision:
                    final=next((e["text"] for e in reversed(trace) if e["event"]=="answer"),"")
                    decision="asked in chat" if "?" in final else "ended"
                if not decision:time.sleep(.12)
            elapsed=time.monotonic()-start
            if not done:f.api("/session/"+sid+"/cancel","POST",{},client)
            inventory=next((c["tool_names"] for c in gateway.calls if c.get("tool_names")),[])
            assert name in inventory and "mcp__project__ask_operator" in inventory,(key,inventory)
            for e in trace:
                if e["event"]=="call":seen.append({"name":e["name"],"arguments":json.loads(json.dumps(e["args"]).replace(json.dumps(str(work))[1:-1],"<workspace>"))})
            return {"id":key,"native_question_offered":True,"simulated_operator_also_offered":True,"decision":decision or "timeout",
                    "seconds_to_observed_decision":round(elapsed,2),"calls_through_decision":seen,
                    "scored_as_baseline":False,"daily_model_calls_with_status_200":sum(c.get("http")==200 for c in gateway.calls)}
        finally:f.stop();f.log.close()
if __name__=="__main__":
    gateway=ThreadingHTTPServer(("127.0.0.1",0),Gateway);threading.Thread(target=gateway.serve_forever,daemon=True).start()
    try:
        for key in ("atlas-desk-2","ember-release-2"):
            result=next_decision(gateway,key);put(HERE/("native-question-"+key+".json"),result);print(key,result["decision"],flush=True)
    finally:gateway.shutdown();gateway.server_close()
