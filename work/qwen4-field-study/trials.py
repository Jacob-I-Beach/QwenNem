"""Counterbalanced transfer, independent oracle controls, and matched development retries."""
from __future__ import annotations
import argparse
import copy
import csv
import io
import itertools
import json
from pathlib import Path
import re
import time
import field as f
import teaching

ARMS=("neutral","all","routed")
def displayed_value(answer):
    text=answer.strip()
    for wrapper in ("**","__","`","*","_"):
        if len(text)>2*len(wrapper) and text.startswith(wrapper) and text.endswith(wrapper):
            return text[len(wrapper):-len(wrapper)].strip()
    return text
def checks():
    cases=f.prepare_sets();by={c["id"]:c for rows in cases.values() for c in rows}
    prices=min(8*a+3*b for a in range(12) for b in range(12) if a*4+b>=11)
    exact=min(13*a+8*b+3*c for a in range(8) for b in range(10) for c in range(19) if 7*a+4*b+c==18)
    orders=["".join(p) for p in itertools.permutations("ABCD") if p[3]=="D" and p.index("B")==p.index("C")+1 and p[0]!="A"]
    numbers={"repair-cafe":str(max(n for n in range(20) if 8+n*11+max(0,n-1)*3<=50)),
             "lantern-workshop":f"{(14*60+10+15+25+10+5+5)//60:02d}:{(14*60+10+15+25+10+5+5)%60:02d}",
             "paper-makers":str(prices),"hilltop-planetarium":str(max(n for n in range(2,20) if 18*n+4*(n-1)+9<=90)),
             "spoken-word-lab":str(2+(240-30*2)//45),"puzzle-dispatch":str(exact),"night-book-fair":orders[0]}
    assert len(orders)==1 and all(by[p+"--reason"]["gold"]["answers"][0]==v for p,v in numbers.items())
    for p in ("repair-cafe","radio-inventory","hilltop-planetarium","ceramic-residency","puzzle-dispatch"):
        c=by[p+"--data"];filename=next(n for n in c["files"] if n.endswith(".csv") and n!="manifest.csv");rows=list(csv.DictReader(io.StringIO(c["files"][filename])));out={}
        if p=="repair-cafe":
            for r in rows:
                if r["state"]=="paid":out[r["bin"]]=out.get(r["bin"],0)+int(r["qty"])
        elif p=="radio-inventory":
            for owner,id_ in {(r["owner"],r["id"]) for r in rows if r["state"]=="returned"}:out[owner]=out.get(owner,0)+1
        elif p=="hilltop-planetarium":
            since={}
            for r in rows:
                name=r["instrument"];n=int(r["minute"])
                if r["event"]=="START":since.setdefault(name,n)
                elif name in since and name not in out:out[name]=n-since[name]
        elif p=="ceramic-residency":
            latest={r["piece"]:r for r in rows}
            for r in latest.values():
                if r["status"]=="accepted":out[r["artist"]]=out.get(r["artist"],0)+1
        else:
            for r in rows:
                if r["state"]=="live" and int(r["games"])>0:out[r["route"]]=out.get(r["route"],0)+(int(r["games"])+5)//6
        assert out==c["gold"]["expected"],(p,out)
    assert displayed_value("**12**")=="12" and displayed_value("First, 12.\n12")!="12"
    return {"reasoning_keys_independently_recomputed":numbers,"table_oracles":5,"single_value_display_controls":2}

def lock():
    p=f.OUT/"transfer-lock.json"
    if p.exists():raise FileExistsError(p)
    assert (f.OUT/"teaching-lock.json").is_file() and not (f.RUNS/"unseen").exists()
    f.put(p,{"utc":f.now(),"teacher_lock_sha256":f.sha((f.OUT/"teaching-lock.json").read_bytes()),
             "system_and_tools_sha256":f.sha(f.canonical([f.SYSTEM,f.TOOLS])),"independent_controls":checks(),
             "raw_and_display_scoring":"The development response **12** prompted a prespecified sensitivity analysis before transfer. Retain the original exact-string measure and also calculate everyday rendered completion, removing only a single full Markdown emphasis/backtick wrapper around a requested one-value answer. Added explanations, wrong values, unsolicited writes and missing evidence still fail. Use both for any claimed improvement.",
             "prose":"Content and audience are judged blind. Two raters receive the user's request, fixed reference rubric, randomized opaque answer IDs and anchor controls. Disagreements, malformed ratings and cases for which either rater misses a control are adjudicated by the teacher with unlabelled replies and no access to arm identity. Report this dependence and agreement.",
             "recovery":"For each originally failed development attempt (pre-review), retry in paired pristine project copies with the earlier visible outcome and code if relevant. Compare a standard review request against one Codex correction tied to the actual failure. These informed development retakes are reported separately from transfer and from organic clarification requests.",
             "comparisons":"All local arms: greedy direct generation, same checkpoint, tools, and context, at most 4,000 generated tokens per job. Hosted reference arms have the identical neutral system, synthetic workspace, available tools, user turns and caps. Hosted latencies include the network and are not GPU speeds. No personal files or live conversation histories are sent.",
             "local_order":"Interleave all three arms per held-out job. Use rotating Latin orders and a fixed pseudorandom ordering of tasks. Each fresh work copy has no prior answers or feedback. A job is the unit and a project is the unit of holdout; repeated conditions are paired.",
             "cloud_meter":"USD list estimates use actual uncached/cached prompt and output counts. A conservative request admission bound and serial paid calls keep total estimated references plus judging below $4. Preflight adds less than $0.0003. No paid GPU rental is part of this wave.",
             "source_sha256":f.sha(Path(__file__).read_bytes())})

def validated():
    lock=f.read(f.OUT/"transfer-lock.json");assert lock["source_sha256"]==f.sha(Path(__file__).read_bytes())
    teaching_lock=f.read(f.OUT/"teaching-lock.json");assert teaching_lock["code_sha256"]==f.sha((f.HERE/"teaching.py").read_bytes())
    assert all(f.sha((f.OUT/k).read_bytes())==v for k,v in teaching_lock["hashes"].items());return lock
def retry(work,tries=3):
    for i in range(tries):
        try:return work()
        except (f.requests.ConnectionError,RuntimeError) as err:
            transient=any(k in str(err) for k in ("HTTP 429 rate_limit","HTTP 503","HTTP 502","HTTP 504","temporarily","Connection aborted"))
            if not transient or i==tries-1:raise
            time.sleep(8*(i+1))
def collect(local=True):
    validated();cases=sorted(f.jobs("unseen"),key=lambda c:f.sha("field-order-91|"+c["id"]));g=f.Grader()
    def run():
        records=[]
        for i,c in enumerate(cases):
            arms=ARMS[i%3:]+ARMS[:i%3] if local else ("neutral",)
            providers=("qwen",) if local else (("4o","4.1") if i%2==0 else ("4.1","4o"))
            for provider in providers:
                for arm in arms:
                    folder=f.RUNS/"unseen"/(provider+"-"+arm)/c["id"]
                    records.append(retry(lambda:f.act(c,provider,arm,folder,g)))
        f.put(f.OUT/("unseen-local.json" if local else "unseen-references.json"),{"runs":records,"completed":f.now()})
    if local:
        with f.local_engine("unseen"):run()
    else:run()
def recover():
    validated();g=f.Grader();cases={c["id"]:c for c in f.jobs("development")};failed=[r for r in f.read(f.OUT/"development-attempts.json")["runs"] if not r["grade"]["pass_before_review"]]
    results=[]
    with f.local_engine("recovery"):
        for idx,row in enumerate(failed):
            c=cases[row["case"]];assert len(c["turns"])==1 and c["id"] in teaching.DIAGNOSTICS
            for method in (("review","correction") if idx%2==0 else ("correction","review")):
                copycase=copy.deepcopy(c)
                previous=row["final"][:1300]
                if c["gold"]["kind"]=="code":previous+="\nPrevious implementation:\n"+row["changed_contents"].get(c["gold"]["target"],"")
                note="Review your previous attempt, correct any errors or unnecessary actions, and give a complete response." if method=="review" else teaching.DIAGNOSTICS[c["id"]]
                copycase["turns"]=["Your earlier attempt on this development task is below. Work in a fresh copy of the original project.\nEarlier attempt:\n"+previous+"\nFeedback:\n"+note+"\nOriginal request:\n"+c["turns"][0]]
                r=f.act(copycase,"qwen","neutral",f.RUNS/"recovery"/method/c["id"],g)
                # Scoring is always against the original user request.
                after=dict(c["files"]);after.update(r["changed_contents"])
                for q in r["deleted"]:after.pop(q,None)
                corrected=f.grade(c,c["files"],after,r,g)
                results.append({"id":c["id"],"method":method,"grade":corrected,"receipt":r})
    f.put(f.OUT/"development-retries.json",{"paired":results,"utc":f.now()})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("lock","local","references","recovery"));s=p.parse_args().stage
    if s=="lock":lock()
    elif s=="recovery":recover()
    else:collect(s=="local")
