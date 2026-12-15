"""Paired retries from the same original code, with and without development-test evidence."""
import hashlib
import json
from run_public import DATA,call
from grade_code import Grader,codeblock
from score_public import extract,correct

def main():
    tasks={t["id"]:t for t in json.loads((DATA/"tasks.json").read_text(encoding="utf-8")) if t["suite"]=="code"}
    originals={r["id"]:r for r in (json.loads(s) for s in (DATA/"local-public.jsonl").read_text(encoding="utf-8").splitlines()) if r["suite"]=="code" and not r["thinking"]}
    grader=Grader();choices=[]
    for key in sorted(tasks,key=lambda k:hashlib.sha256(("repairv1|"+k).encode()).hexdigest()):
        x=tasks[key]
        public=[v for v in x["cases"] if v["kind"]=="public"]
        hidden=[v for v in x["cases"] if v["kind"]=="heldout"]
        development=sorted([v for v in hidden if len(json.dumps(v["args"]))<=800],key=lambda v:hashlib.sha256(json.dumps(v["args"]).encode()).hexdigest())[:2]
        reserved=[v for v in hidden if v not in development]
        if len(reserved)<2:continue
        first=originals[key]["answer"]
        original_grade=grader.check(codeblock(first),x["function"],reserved)
        if not original_grade["pass"]:
            choices.append((key,x,first,original_grade,public+development,reserved))
        if len(choices)==3:break
    out=DATA/"repair-results.jsonl"
    finished={(r["id"],r["arm"]) for r in (json.loads(l) for l in out.read_text(encoding="utf-8").splitlines())} if out.exists() else set()
    for i,(key,item,first,base,dev,heldout) in enumerate(choices):
        feedback=grader.check(codeblock(first),item["function"],dev,include_feedback=True)
        for arm in (("blind","executed_feedback") if i%2==0 else ("executed_feedback","blind")):
            if (key,arm) in finished:continue
            msg="Review the solution above for edge cases and efficiency. Give the final, complete Python solution in one fenced code block."
            if arm=="executed_feedback":
                msg+="\nThe local harness executed that first submission on a separate development set. Results:\n"+json.dumps(feedback)[:3800]
            msgs=[{"role":"user","content":item["prompt"]},{"role":"assistant","content":first},
                  {"role":"user","content":msg}]
            rec=call(msgs,False,cap=3072)
            result=grader.check(codeblock(rec["answer"]),item["function"],heldout)
            rec.update(id=key,title=item["title"],arm=arm,original=base,development_feedback=feedback,heldout=result)
            with out.open("a",encoding="utf-8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
            print(item["title"],arm,result["passed"],result["total"],flush=True)
    # Two diagnostic retries, retained separately from all primary pass rates.
    all_tasks={t["id"]:t for t in json.loads((DATA/"tasks.json").read_text(encoding="utf-8"))}
    primary=json.loads((DATA/"scored.json").read_text(encoding="utf-8"))
    sensitivity=DATA/"sensitivity.jsonl"
    saved={r["suite"] for r in (json.loads(l) for l in sensitivity.read_text(encoding="utf-8").splitlines())} if sensitivity.exists() else set()
    for suite in ("code","math"):
        if suite in saved:continue
        pool=[]
        for row in primary:
            if row["suite"]!=suite:continue
            for on in (False,True):
                x=row["scores"]["qwen_on" if on else "qwen_off"]
                if x["finish"]=="length" and not x["pass"]:pool.append((row["id"],on))
        if not pool:continue
        key,on=min(pool,key=lambda pair:hashlib.sha256(("budget-v1|"+pair[0]+str(pair[1])).encode()).hexdigest())
        item=all_tasks[key];rec=call([{"role":"user","content":item["prompt"]}],on,cap=8192,budget=6144)
        if suite=="code":result=grader.check(codeblock(rec["answer"]),item["function"],item["cases"])["pass"]
        else:result=correct(item,extract(item,rec["answer"]))
        rec.update(id=key,suite=suite,thinking=on,larger_cap_pass=result)
        with sensitivity.open("a",encoding="utf-8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
        print("Budget diagnostic",suite,on,rec["finish"],rec["usage"].get("completion_tokens"),result,flush=True)

if __name__=="__main__":main()
