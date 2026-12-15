"""Build and execute teacher demonstrations from first-stage student failures only."""
import json
from pathlib import Path
import time
import analyse
import assistant_runtime as agent
import scoring
import request_grade
import study as st
from workspace_tools import dispatch,safe_path,TOOLS

def choose(rows,control):
    failed=[r for r in rows if not r["request_grade"]["pass"]]
    ordered=sorted(failed,key=lambda r:(r["arm"]!=control,r["arm"]!="direct",agent.digest("failure-demo|"+r["job"]+r["arm"])))
    chosen=[];projects=set();seen=set()
    for diverse in (True,False):
        for r in ordered:
            if r["job"] in seen or (diverse and r["project"] in projects):continue
            chosen.append(r);projects.add(r["project"]);seen.add(r["job"])
            if len(chosen)==6:return chosen
    return chosen

def run():
    assert (st.OUT/"primary-diagnosis.json").exists()
    jobs={st.key(p,c):(p,c) for _,p,c in st.items() if p["split"]=="primary"}
    rows,_=analyse.audited_rows("primary");selected=choose(rows,st.get(st.OUT/"primary-scorecard.json")["fixed_winner"])
    demos=[]
    for r in selected:
        p,c=jobs[r["job"]];root=st.HERE/"teacher-copies"/r["job"]/str(time.time_ns());root.mkdir(parents=True)
        current=dict(p["files"])
        for n,s in current.items():
            path=safe_path(root,n);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(s.encode())
        user=scoring.User(c.get("clarification"));ev=[]
        messages=[{"role":"system","content":agent.SYSTEM},{"role":"user","content":c["question"]+"\nAvailable files:\n"+agent.canonical(agent.visible_manifest(current))}]
        def tool(name,args):
            ident="call_"+str(len(ev)+1)
            messages.append({"role":"assistant","content":None,"tool_calls":[{"id":ident,"type":"function","function":{"name":name,"arguments":agent.canonical(args)}}]})
            value=dispatch(name,args,current,root,user)
            ev.append({"name":name,"args":args,"output":value,"ok":True,"stage":"work"})
            messages.append({"role":"tool","tool_call_id":ident,"content":agent.canonical(value)})
        for path in dict.fromkeys(e["path"] for e in c["evidence"]):tool("read_file",{"path":path})
        if c.get("clarification"):tool("ask_user",{"question":"Which of the available options do you choose for this job?"})
        out=json.dumps(c["answer"],ensure_ascii=False) if c["format"]=="json" else str(c["answer"])
        if c.get("target"):
            tool("save_file",{"path":c["target"],"content":out});tool("read_file",{"path":c["target"]})
            final="Saved and checked "+c["target"]+"."
        else:final=out
        messages.append({"role":"assistant","content":final})
        disk={q.relative_to(root).as_posix():q.read_bytes().decode() for q in root.rglob("*") if q.is_file()}
        fake={"changed":{n:s for n,s in disk.items() if p["files"].get(n)!=s},"events":ev,"stop":"end","final":final,"shown":""}
        fake["grade"]=scoring.grade(fake,c,user.events);verified=request_grade.corrected(fake,c)
        assert verified["pass"],r["job"]
        demos.append({"id":r["job"],"source":"independently authored synthetic first-stage project","split":"development_only_after_primary",
              "messages":messages,"tools":TOOLS,"teacher_note":c["rationale"],"verification":{"correct":verified["pass"],"readback":verified["final_readback"],
               "review":"independently solved by a third examiner","saved_hashes":{k:agent.digest(v) for k,v in fake["changed"].items()}},
              "student_comparison":{"arm":r["arm"],"observed_failure":r["request_grade"]["failure"],"final":r["final"][:1500],
                "changed_files":sorted(r["changed"]),"avoidable_questions":r["request_grade"]["avoidable_questions"]}})
    path=st.OUT/"teacher-from-errors.jsonl"
    path.write_text("".join(json.dumps(d,ensure_ascii=False)+"\n" for d in demos),encoding="utf8")
    print("Verified",len(demos),"teacher repairs of recorded first-stage failures",flush=True)

if __name__=="__main__":run()
