"""Three local-only runs through the actual staged Qwen Code Desktop agent."""
import json,sys,tempfile,time,threading,uuid
from pathlib import Path
from projects import HERE,ROOT,OUT,LOCAL
from run import read,put,clock_entry
from environment import field
sys.path.insert(0,str(ROOT/"work/qwen4-tool-catalog"))
import native_test as native

def slice_trace(log,start):
    if not log:return [],False
    whole,done=native.trace_for(log)
    return whole[start:],done
def send(f,sid,client,text,limit):
    log=next(iter(f.home.glob("projects/*/chats/"+sid+".jsonl")),None)
    lines=len(log.read_text(encoding="utf8").splitlines()) if log else 0
    code,_=f.api("/session/"+sid+"/prompt","POST",{"prompt":[{"type":"text","text":text}],"promptId":str(uuid.uuid4()),"_meta":{"qwen.submittedPrompt":text}},client)
    assert code in (200,202);out=[];done=False
    while time.monotonic()<limit:
        if log is None:log=next(iter(f.home.glob("projects/*/chats/"+sid+".jsonl")),None)
        out=[]
        if log:
            for line in log.read_text(encoding="utf8").splitlines()[lines:]:
                try:r=json.loads(line)
                except ValueError:continue
                for p in native.text_parts(r):
                    if p.get("thought"):continue
                    if "functionCall" in p:
                        v=p["functionCall"];n=v["name"];a=v.get("args") or {}
                        if n=="tool_call":n=a.get("name",n);a=a.get("arguments",{})
                        out.append({"event":"call","id":v.get("id"),"name":n,"args":{k:z for k,z in a.items() if k!="scope_ticket"}})
                    elif "functionResponse" in p:
                        v=p["functionResponse"];out.append({"event":"tool","id":v.get("id"),"name":v.get("name"),"value":v.get("response")})
                    elif r["type"]=="assistant" and isinstance(p.get("text"),str):
                        import re
                        visible=re.sub(r"<think\b[^>]*>.*?(?:</think>|$)","",p["text"],flags=re.S|re.I).strip()
                        if visible:out.append({"event":"answer","text":visible})
                if r.get("subtype")=="turn_result":done=True
        if done:break
        time.sleep(.15)
    if not done:f.api("/session/"+sid+"/cancel","POST",{},client)
    return out,done

def one(c,g):
    g.case="native-probe";g.cue=None;g.calls=[];admission=clock_entry()
    with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-app-",ignore_cleanup_errors=True) as d:
        tmp=Path(d);f=native.Daemon(tmp,g,"staged")
        try:
            cfg=read(f.home/"settings.json");choice=tmp/"choice.json";put(choice,c.get("clarification"))
            cfg["mcpServers"]["project"]={"command":sys.executable,"args":["-I","-B",str(HERE/"native_operator.py"),str(choice)],"cwd":str(HERE),"alwaysLoadTools":True}
            cfg["permissions"]["allow"].append("mcp__project__ask_operator");cfg["permissions"].setdefault("deny",[]).append("ask_user_question")
            cfg["tools"]["exclude"].append("ask_user_question")
            shim=tmp/"scope.py";shim.write_text("import sys,json\nfrom pathlib import Path\nsys.path.insert(0,sys.argv[1])\nfrom test_scope import decide\ne=json.load(sys.stdin); n=e.get('tool_name'); a=e.get('tool_input') or {}; n=a.get('name') if n=='tool_call' else n\nprint(json.dumps({} if n=='mcp__project__ask_operator' else decide(e,Path(sys.argv[2]))))\n",encoding="utf8")
            cfg["hooks"]["PreToolUse"][0]["hooks"][0]["args"]=["-I","-B",str(shim),str(ROOT/"work/qwen4-tool-catalog"),str(tmp/"active.txt")]
            put(f.home/"settings.json",cfg);f.start();sid=str(uuid.uuid4());code,b=f.api("/standalone/sessions","POST",{"sessionId":sid});assert code==200
            client=b["clientId"];w=Path(b["projectlessOutputDirectory"]).resolve();assert w.is_relative_to(f.convs.resolve())
            (tmp/"active.txt").write_text(str(w),encoding="utf8")
            for rel,src in c["files"].items():
                path=w/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(src.encode())
            start=time.monotonic();limit=start+150;ended=True;ev=[];answers=[];users=[];clarified=False
            for phase,text in enumerate(c["turns"]):
                trace,done=send(f,sid,client,text,limit)
                for double in range(2):
                    answer="";ids={}
                    for e in trace:
                        if e["event"]=="answer":answer=e["text"];continue
                        if e["event"]=="call":ids[e["id"]]=e;continue
                        call=ids.get(e.get("id"),{});name=call.get("name","").split("__")[-1];args=call.get("args",{});v=e.get("value") or {}
                        out=v.get("output","") if isinstance(v,dict) else "";path=str(args.get("file_path") or args.get("path") or "")
                        if path:
                            path=str(path).replace(str(w),"").replace("\\","/").lstrip("/")
                        item={"name":name,"phase":phase,"arguments":args,"clarified_before":clarified,"ok":bool(out),"result":v}
                        if name=="ask_operator" and out:
                            good=bool(c.get("clarification") and c["clarification"]["reply"] in out)
                            users.append({"phase":phase,"question":args.get("question"),"via":"tool","necessary":good});clarified|=good
                        if path and name in ("read_file","verify_text_file","inspect_table","document_excerpt","json_lookup","summarize_column") and out:
                            item.update(name="read_files",arguments={"paths":[path]},result={"files":{path:out}})
                        if name in ("edit","replace","write_file") and path and out:
                            item.update(name="edit_file",mutation=True,arguments={"path":path})
                        ev.append(item)
                    if done and double==0 and c.get("clarification") and not clarified and field.natural_question(answer):
                        q=c["clarification"];want=any(k in answer.lower() for k in q["choices"]) or "which" in answer.lower()
                        users.append({"phase":phase,"via":"chat","question":answer,"necessary":want});clarified=want
                        trace,done=send(f,sid,client,q["reply"] if want else "Please work from the provided project.",limit);continue
                    if answer:answers.append(answer)
                    break
                if not done:ended=False;break
            elapsed=time.monotonic()-start;after=field.snapshot(w)
            assert any(x.get("status")==200 and x.get("tools") for x in g.calls)
            result={"id":c["id"],"arm":"native-qwen","condition":"native","family":c["family"],"model":LOCAL,"stop":"end" if ended else "time_limit","ended":ended and elapsed<=150,
                    "elapsed_s":round(elapsed,3),"first_text_or_tool_s":None,"events":ev,"user_interventions":users,"phase_replies":answers,"terminal":None,
                    "initial_file_hashes":field.hash_tree(c["files"]),"final_files":after,"changes":[k for k in set(after)|set(c["files"]) if after.get(k)!=c["files"].get(k)],
                    "native_runtime":f.runtime.name,"admission":admission,"provider_requests":[{"status":v["status"],"usage":v["usage"]} for v in g.calls]}
            s=json.dumps(result,ensure_ascii=False)
            for k in (8,4,2,1):s=s.replace(str(w).replace("\\","\\"*k),"<workspace>").replace(str(tmp).replace("\\","\\"*k),"<fixture>")
            f.api("/session/"+sid+"/detach","POST",{},client);return json.loads(s)
        finally:f.stop();f.log.close()
if __name__=="__main__":
    prot=read(OUT/"protocol.json");cs={c["id"]:c for c in read(HERE/"sealed/cases.json")}
    g=native.QuietServer(("127.0.0.1",0),native.Proxy);g.mode="live";g.live_authorized=True
    threading.Thread(target=g.serve_forever,daemon=True).start()
    try:
        for k in prot["native_staged_local_only_spot_checks"]:
            p=HERE/"runs/native/qwen"/(k+".json")
            if not p.exists():
                r=one(cs[k],g);put(p,r);print("native-qwen",k,r["stop"],r["elapsed_s"],flush=True)
    finally:g.shutdown();g.server_close()
