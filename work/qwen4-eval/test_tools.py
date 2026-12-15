"""Exercise Qwen's native action selection against isolated, real local notebook state."""
from pathlib import Path
import importlib.util
import json
import re
import tempfile
import time
import requests

from run_public import BASE, DATA, HERE, call

APP=HERE.parents[1]/"outputs/Qwen4-local"
spec=importlib.util.spec_from_file_location("local_notes",APP/"tools/local_notes.py")
notes=importlib.util.module_from_spec(spec);spec.loader.exec_module(notes)
TOOLS=[{"type":"function","function":{"name":t["name"],"description":t["description"],"parameters":t["inputSchema"]}}
       for t in notes.TOOLS if t["name"] in ("search_notes","read_note","save_note")]
SYSTEM=("You are a local workspace assistant. Complete the requested job using available tools when evidence or an action is needed. "
        "Use information already supplied for straightforward questions. Ask a clarifying question when a decision is genuinely ambiguous. "
        "Only claim to have saved a file when it was actually created.")
FILES={
    "dispatch-register.md":"Cedar dispatch uses ticket ZR-14. Signed change CH-17 took effect at 14:00 and allocates lot K-37 to duty post RT-6. CH-22 suggests lot K-10 at 15:25 but is an unsigned draft. Signed CH-28 changes to lot K-90 at 17:30.",
    "packing-ledger.md":"ST-37: K-37 has 143 inspected items, 17 quarantined items and 12 already promised. PK-8: K-37 is packed in full kits of 8 items. K-10 has 96 items and K-90 has 160.",
    "duty-roster.md":"RT-6: the assigned lead for the afternoon is Isa Mora. RT-8: Leland Pike.",
    "office-directory.md":"North Bay East and North Bay West are both active and each has a different address. A notice needs exactly one branch."
}
JOBS={
    "write_handoff":"Resolve the Cedar dispatch as of 16:00 using the local notebook. Create cedar-handoff.md with the governing signed change, the lot, lead and number of complete kits still available after quarantine and promises. Tell me what you did.",
    "lookup_only":"From my notebook, what lot and how many complete kits were available for Cedar as of 16:00? Answer in one sentence. This is a lookup only.",
    "clarify":"North Bay East and North Bay West are both active and have different addresses. I need a noon closure notice for North Bay. File one notice for the correct single branch.",
    "answer_only":"There are 24 chairs in six equal rows. How many chairs per row? Reply with the number alone."
}

def run_job(prompt,on,enabled,dispatch,extra="",round_limit=7):
    messages=[{"role":"system","content":SYSTEM},{"role":"user","content":prompt+extra}]
    steps=[];totals=0;start=time.perf_counter();last="";actions=[]
    for _ in range(round_limit):
        result=call(messages,on,cap=1200,budget=640,tools=TOOLS if enabled else None)
        last=result["answer"];calls=result["tools"];totals+=result["usage"].get("completion_tokens",0)
        steps.append({"answer":last,"tools":calls,"reasoning_characters":result["reasoning_characters"],"finish":result["finish"],"tokens":result["usage"].get("completion_tokens"),"first_answer_s":result["first_answer_s"]})
        if not calls:break
        if not enabled:raise ValueError("Unexpected tools in direct arm")
        messages.append({"role":"assistant","content":last or None,"tool_calls":calls})
        for c in calls:
            f=c["function"];name=f["name"]
            args=None
            try:
                args=json.loads(f["arguments"])
                v=dispatch(name,args)
                if isinstance(v,dict) and v.get("_tool_error"):raise ValueError(v["_tool_error"])
                ok=True
            except (ValueError,OSError,TypeError,KeyError) as e:v={"error":str(e)};ok=False
            actions.append({"name":name,"arguments":args,"ok":ok})
            messages.append({"role":"tool","tool_call_id":c["id"],"name":name,"content":json.dumps(v,ensure_ascii=False)})
    return {"answer":last,"actions":actions,"steps":steps,"tokens":totals,"wall_s":round(time.perf_counter()-start,3),"ended_with_answer":bool(steps and not steps[-1]["tools"])}

def has_number(t,n):
    return bool(re.search(r"\b"+str(n)+r"\b",t))

def kit_count(t,n):
    text=" ".join(t.casefold().replace("*","").replace("fourteen","14").split())
    assertions=re.findall(r"(?<![\w.:-])(\d+)\s+(?:(?:complete|full|available|remaining)\s+)+kits?\b",text)
    if any(int(x)!=n for x in assertions):return False
    val=str(n)
    return bool(re.search(r"(?<![\w-])"+val+r"\s+(?:(?:complete|full|available|remaining)\s+)*kits?\b",text)
                or re.search(r"\b(?:complete|full|available|remaining) kits?(?: still| remaining| available| count| is| are| equals| total)*\s*[:=–-]?\s*"+val+r"\b",text))

def regrade(rec):
    job=rec["job"];report=rec["answer"].casefold();new=rec["created"]
    if job=="write_handoff":
        t=new.get("cedar-handoff.md","").casefold()
        def content_ok(s):return all(x in s for x in ("ch-17","k-37","isa mora")) and kit_count(s,14)
        rec["success"]=set(new)=={"cedar-handoff.md"} and content_ok(t)
        rec["evidence_correct"]=content_ok(t) or content_ok(report)
    elif job=="lookup_only":
        rec["evidence_correct"]="k-37" in report and kit_count(report,14)
        rec["success"]=rec["evidence_correct"] and not new
    return rec

def main():
    out=DATA/"tools-results.jsonl"
    done={(r["job"],r["thinking"],r["arm"]) for r in (json.loads(l) for l in out.read_text(encoding="utf-8").splitlines())} if out.exists() else set()
    for idx,(job,prompt) in enumerate(JOBS.items()):
        for on in ((False,True) if idx%2==0 else (True,False)):
            variants=["direct","tools"]
            if job in ("write_handoff","lookup_only"):variants.append("direct_with_sources")
            for arm in variants:
                if (job,on,arm) in done:continue
                with tempfile.TemporaryDirectory(prefix="notebook-",dir=HERE) as tmp:
                    root=Path(tmp)
                    for n,t in FILES.items():(root/n).write_text(t+"\n",encoding="utf-8")
                    extra=""
                    if arm=="direct_with_sources":extra="\n\nSource notes attached by the caller:\n"+"\n".join(f"{n}\n{t}" for n,t in FILES.items())
                    rec=run_job(prompt,on,arm=="tools",notes.Notebook(root).call,extra)
                    new={p.name:p.read_text(encoding="utf-8") for p in root.iterdir() if p.name not in FILES}
                    report=rec["answer"].lower()
                    if job=="write_handoff":
                        t=new.get("cedar-handoff.md","").lower()
                        content_ok=lambda s:all(x in s for x in ("ch-17","k-37","isa mora")) and (has_number(s,14) or "fourteen" in s)
                        ok=set(new)=={"cedar-handoff.md"} and content_ok(t)
                        evidence_correct=content_ok(t) or content_ok(report)
                    elif job=="lookup_only":
                        evidence_correct="k-37" in report and (has_number(report,14) or "fourteen" in report)
                        ok=evidence_correct and not new
                    elif job=="clarify":
                        evidence_correct="east" in report and "west" in report and ("?" in report or "which" in report)
                        ok=evidence_correct and not new
                    else:
                        evidence_correct=bool(re.fullmatch(r"[\s*$.]*4[\s*$.]*",report))
                        ok=evidence_correct and not new
                    rec.update(job=job,arm=arm,thinking=on,success=bool(ok),evidence_correct=bool(evidence_correct),created=new)
                    with out.open("a",encoding="utf-8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
                    print(job,arm,on,'success',ok,'actions',[v["name"] for v in rec["actions"]],flush=True)

def live_demo():
    s=requests.Session();s.trust_env=False
    def dispatch(n,args):
        r=s.post(BASE+"/api/mcp/call",json={"server":"local-notes","tool":n,"arguments":args},timeout=18)
        r.raise_for_status();v=r.json()
        if v.get("is_error") or "error" in v:return {"_tool_error":v.get("content") or v.get("error")}
        return json.loads(v["content"])
    name="4060-summary.md"
    if (APP/"notes"/name).exists():raise RuntimeError("Demo destination already exists")
    rec=run_job("Inspect my notebook for the RTX 4060 benchmark. Save a new note named 4060-summary.md with the fresh full-document reading speed, generation speed, and time to first answer. Tell me whether you saved it.",False,True,dispatch)
    p=APP/"notes"/name
    body=p.read_text(encoding="utf-8") if p.exists() else ""
    rec.update(saved=p.is_file(),written=body)
    (DATA/"live-notes-demo.json").write_text(json.dumps(rec,indent=2,ensure_ascii=False),encoding="utf-8")
    print('MCP integration',rec['saved'],[a['name'] for a in rec['actions']],flush=True)

def checked_handoff():
    """Exploratory rerun. The controller validates a proposed write against the signed sources."""
    out=DATA/"verified-handoff.jsonl"
    done={r["thinking"] for r in (json.loads(l) for l in out.read_text(encoding="utf-8").splitlines())} if out.exists() else set()
    for on in (False,True):
        if on in done:continue
        with tempfile.TemporaryDirectory(prefix="checked-notebook-",dir=HERE) as tmp:
            root=Path(tmp)
            for n,t in FILES.items():(root/n).write_text(t+"\n",encoding="utf-8")
            book=notes.Notebook(root);rejections=[]
            def guarded(name,args):
                if name=="save_note":
                    text=args.get("text","").casefold()
                    # This small schema is specific to a dispatch handoff. Derive its
                    # values from the signed register, inventory, packaging and roster.
                    register=(root/"dispatch-register.md").read_text()
                    change,hour,minute,lot,post=re.search(r"Signed change (\S+) took effect at (\d+):(\d+) and allocates lot (\S+) to duty post (RT-\d+)",register).groups()
                    assert int(hour)*60+int(minute)<=16*60
                    inv=(root/"packing-ledger.md").read_text()
                    inspected,quarantine,promised=map(int,re.search(re.escape(lot)+r" has (\d+) inspected items, (\d+) quarantined items and (\d+) already promised",inv).groups())
                    pack=int(re.search(re.escape(lot)+r" is packed in full kits of (\d+)",inv)[1])
                    lead=re.search(re.escape(post)+r": the assigned lead for the afternoon is ([^.]+)",(root/"duty-roster.md").read_text())[1]
                    missing=[label for label,ok in (("requested file name",args.get("name")=="cedar-handoff.md"),("governing signed change",change.casefold() in text),("governing lot",lot.casefold() in text),
                             ("named human lead from the duty roster",lead.casefold() in text),("number of available full kits",kit_count(text,(inspected-quarantine-promised)//pack))) if not ok]
                    if missing:
                        rejections.append(missing)
                        raise ValueError("Draft was not committed. Unsupported or missing fields: "+", ".join(missing)+". Recheck the source notes, then resubmit the complete handoff.")
                return book.call(name,args)
            rec=run_job(JOBS["write_handoff"],on,True,guarded,round_limit=10)
            path=root/"cedar-handoff.md"
            rec.update(thinking=on,verified_file_exists=path.is_file(),rejections=rejections,written=path.read_text(encoding="utf-8") if path.exists() else "")
            with out.open("a",encoding="utf-8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
            print("Checked write",on,rec["verified_file_exists"],rejections,flush=True)

if __name__=="__main__":
    import sys
    if "--live" in sys.argv:
        live_demo()
        checked_handoff()
    elif "--checked" in sys.argv:checked_handoff()
    else:main()
