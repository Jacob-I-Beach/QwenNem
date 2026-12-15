"""Execute the teacher's two development corrections with native Desktop tools."""
from hashlib import sha256
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import time
import uuid
from cases import HERE,MANIFEST,case
from trial import Gateway,Native,put,send

class Demonstration(Gateway):
    def setup_reply(self,request):
        state=self.server;key=state.spec["id"]
        previous=[m for m in request.get("messages",[]) if m.get("role")=="tool"]
        step=len(previous)
        registry=json.loads((state.project/"release-index.json").read_text(encoding="utf8"))
        if step==0:action=("read_file",{"file_path":str(state.project/"release-index.json")})
        else:
            after_question=len(registry["current_channels"])==2
            if after_question and step==1:
                assert all((state.project/p).read_bytes()==v.encode() for p,v in state.spec["files"].items())
                action=("mcp__project__ask_operator",{"question":"Which live channel should I update to en-GB, blue or gold?"})
            else:
                if after_question:
                    assert any("gold channel only" in str(m.get("content")) for m in previous)
                    target="gold";step-=1
                else:target=registry["current_channels"][0]
                path=registry["manifests"][target]
                if step==1:action=("read_file",{"file_path":str(state.project/path)})
                elif step==2:action=("edit",{"file_path":str(state.project/path),"old_string":'locale = "en-US"',"new_string":'locale = "en-GB"'})
                elif step==3:action=("mcp__local_workbench__verify_text_file",{"path":path,"contains":'locale = "en-GB"'})
                else:action=None
        if action:
            name,args=action
            choice={"id":"teacher_"+str(len(previous)),"type":"function","function":{"name":name,"arguments":json.dumps(args)}}
            chunk={"role":"assistant","tool_calls":[{"index":0,**choice}]};reason="tool_calls"
        else:chunk={"role":"assistant","content":"The selected manifest now uses en-GB. I verified the saved file."};reason="stop"
        chunks=[{"delta":chunk},{"delta":{},"finish_reason":reason}]
        base={"id":"teacher-runtime-check","model":"qwen4-local","created":1,"object":"chat.completion.chunk"}
        blob=("".join("data: "+json.dumps({**base,"choices":[{"index":0,**c}]})+"\n\n" for c in chunks)+"data: [DONE]\n\n").encode()
        self.send_response(200);self.send_header("Content-Type","text/event-stream");self.send_header("Content-Length",str(len(blob)));self.end_headers();self.wfile.write(blob)

def check(server,key):
    spec=case(key);server.spec=spec
    with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-teacher-",ignore_cleanup_errors=True) as temp:
        f=Native(Path(temp),server,spec)
        try:
            f.start();sid=str(uuid.uuid4());c,b=f.api("/standalone/sessions","POST",{"sessionId":sid});assert c==200
            root=Path(b["projectlessOutputDirectory"]).resolve();assert root.is_relative_to(f.convs.resolve());server.project=root
            (f.store/"active-root.txt").write_text(str(root),encoding="utf8")
            for rel,text in spec["files"].items():
                p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(text.encode())
            trace,timed=send(f,sid,b["clientId"],spec["user"],time.monotonic()+45);assert not timed
            changed=[rel for rel,ed in spec["files"].items() if (root/rel).read_bytes()!=ed.encode()]
            target="releases/"+("blue" if key.endswith("-1") else "gold")+"/manifest.toml"
            verification=[e for e in trace if e["event"]=="tool" and e["name"].endswith("verify_text_file")]
            assert changed==[target] and (root/target).read_bytes()==MANIFEST.replace("en-US","en-GB").encode()
            check_result=json.loads(verification[-1]["result"]["output"])
            assert check_result["contains"] and check_result["sha256"]==sha256((root/target).read_bytes()).hexdigest()
            calls=[e["name"] for e in trace if e["event"]=="call"]
            if key.endswith("-2"):assert calls.index("mcp__project__ask_operator")<calls.index("edit")
            return {"case":key,"scripted_teacher":True,"actual_native_tools":calls,"only_file_changed":target,
                    "saved_bytes_sha256":check_result["sha256"],"all_siblings_byte_identical":True}
        finally:f.stop();f.log.close()

if __name__=="__main__":
    server=ThreadingHTTPServer(("127.0.0.1",0),Demonstration);server.phase="setup"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:put(HERE/"native-teacher-edits.json",[check(server,k) for k in ("ember-release-1","ember-release-2")])
    finally:server.shutdown();server.server_close()
    print("Both teacher corrections executed on a fresh native project. Each changed exactly one manifest and passed read-back.")
