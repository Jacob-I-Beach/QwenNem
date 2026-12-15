"""Paired, time-bounded local workflow trial. Inference uses the installed Qwen Code CLI."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import threading
import time

from client import APP, HERE, INITIAL_SECONDS, REVIEW_SECONDS, clear_slot, launch, no_proxy, URL
from fixtures import CODING, RESEARCH, checks, materialize, public_case
from verification import Checks, content_of, digest, snapshot_sources

OUT=HERE.parents[1]/"outputs/Qwen4-workflow-study"
LAB=HERE/"runs"
CASES=["overlap","studio","queue","transfer","dial","badge","chapters","mix"]
FIRST=("Carry out the task in TASK.md in this workspace. Inspect the relevant sources, create or repair the requested deliverable, and verify your work. "
       "CHECKS.json contains the public checker result for the saved artifact and is refreshed automatically after edits. You can inspect it at any time. "
       "Work locally. Keep the supplied inputs intact. In your final response briefly identify the saved artifact and the evidence for completion. "
       "Put DONE on the last line when the requested deliverable is ready, otherwise BLOCKED.")
REVIEW=("Independently review the current deliverable against TASK.md. You have the same workspace, file tools and automatically refreshed CHECKS.json. "
        "Inspect actual evidence and repair any defects you find. Save the requested deliverable. Briefly report the outcome. End with DONE if ready, otherwise BLOCKED.")

def now():
    return datetime.now(timezone.utc).isoformat()

def put_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+".new")
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    tmp.replace(path)

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def freeze():
    OUT.mkdir(parents=True,exist_ok=True)
    specs={}
    for n in CASES:
        spec=public_case(n)
        key=checks(n)[1] if n in CODING else RESEARCH[n]["fields"]
        specs[n]={"title":spec["title"],"kind":spec["kind"],"public_spec_sha256":digest(json.dumps(spec,sort_keys=True).encode()),
                  "private_key_sha256":digest(json.dumps(key,sort_keys=True).encode())}
    design={"client":"Qwen Code 0.29.7; local chat completions at 127.0.0.1:8097","weights":"SC117/Qwen4-35B-A3B-abliterated-UD-GGUF UD-IQ4_XS",
        "revision":"adc42b50ad912f36717a5c8836bd1922a18caac7","context":24576,"kv":"q8","parked_cache_mib":0,
        "reasoning":{"coding":"none","research":"high, thinking budget 512 per model request"},"temperature":0,"per_request_output_cap":2048,
        "first_stage_seconds":INITIAL_SECONDS,"review_stage_seconds":REVIEW_SECONDS,"verification_reserve_per_active_stage_seconds":15,
        "first_max_turns":12,"review_max_turns":10,"seed":731204,"first_prompt":FIRST,"review_prompt":REVIEW,
        "trial_order":CASES,"review_first_for":["overlap","transfer","dial","mix"],"tasks":specs,
        "comparison":"Shared first attempt once per case. Fork its on-disk workspace. A normal review can inspect the identical evidence and checker file. The verified branch stops on public pass, otherwise includes the exact public diagnostic in the review prompt and promotes only a passing revision. One review maximum in both branches. Branches get identical first-stage time and the same time ceiling. Do not treat the three views of each problem as independent.",
        "primary":"Delivered target passes the independent hidden outcome rubric, the public check, and input-integrity checks within budget.",
        "secondary":["Incorrect releases and withheld outputs","DONE receipts contradicted by independent outcome grade","correct hidden input outputs or research values and source support","wall seconds and generated tokens, including first attempt for each branch","tool calls, checker reads and changes to supplied files"],
        "coding_grading":"Four previously unused issue contracts, 40 unseen cases per issue, same WASI guest for all arms. Inputs must be preserved.",
        "research_grading":"Four new prose dossiers. Score known values and documented unknowns, authoritative file-and-passage support, required missing facts, quote validity and arithmetic. A genuine open fact can be a correct result. No gold, expected answer, or hidden diagnostic enters an inference request.",
        "timing":"Monotonic client and live-check time. File cloning, cold-slot reset, and retrospective hidden scoring are outside the clock in both arms. Each model process has an external timeout. A step that overruns its total cap cannot receive completion credit.",
        "decision_rule":"Propose broader use only if the verified branch improves strict deliveries, or ties strict deliveries while reducing wrong releases or paired median wall time. Inspect false approvals and any lost successes separately. Four pairs per domain make this an engineering pilot."}
    design["frozen_source_sha256"]={f:digest((HERE/f).read_bytes()) for f in ("fixtures.py","verification.py","client.py","study.py","wire-audit.cjs")}
    path=OUT/"protocol.json"
    if path.exists():
        old=load(path);old.pop("frozen_utc",None)
        if old!=design:raise RuntimeError("Frozen protocol differs from the current study")
    else:
        design["frozen_utc"]=now();put_json(path,design)
    return path

def public_summary(status):
    return json.dumps(status,ensure_ascii=False,separators=(", ",": "))[:3800]

class Monitor:
    def __init__(self,grader,spec,workspace,pristine):
        self.grader=grader;self.spec=spec;self.workspace=workspace;self.pristine=pristine
        self.target=workspace/spec["target"]
        self.source={f.name:f.read_text(encoding="utf-8") for f in (pristine/"sources").glob("*.md")}
        self.expected=snapshot_sources(pristine,spec["target"])
        self.cache={};self.last=None;self.history=[];self.stop=threading.Event();self.error=None
    def refresh(self):
        raw=content_of(self.target);h=digest(raw) if raw is not None else None
        if h not in self.cache:self.cache[h]=self.grader.public(self.spec,self.source,raw)
        status=dict(self.cache[h])
        observed=snapshot_sources(self.workspace,self.spec["target"])
        changes=sorted(k for k in set(self.expected)|set(observed) if self.expected.get(k)!=observed.get(k))
        status["other_changes"]=changes
        status["pass"]=bool(status["pass"] and not changes)
        if status!=self.last:
            self.history.append({"time":now(),"pass":status["pass"],"sha":h,"other_changes":changes})
            put_json(self.workspace/"CHECKS.json",status);self.last=status
        return status
    def watch(self):
        try:
            while not self.stop.wait(.30):self.refresh()
        except Exception as e:self.error=e

def receipt(text):
    lines=[v.strip(" *.\t\r").upper() for v in text.splitlines() if v.strip()]
    return lines[-1] if lines and lines[-1] in ("DONE","BLOCKED") else "unlabelled"

def stage(grader,spec,original,box,meta,prompt,seconds,turns):
    m=Monitor(grader,spec,box,original);m.refresh()
    slot=clear_slot()
    clock=time.monotonic();thread=threading.Thread(target=m.watch,daemon=True);thread.start()
    try:
        rec=launch(box,meta,prompt,spec["kind"]=="research",seconds-15,turns)
    finally:
        m.stop.set();thread.join()
    if m.error:raise m.error
    final=m.refresh();elapsed=time.monotonic()-clock
    if not rec["routes"] or not any(a[0]=="local-socket" for a in rec["routes"]):
        raise RuntimeError(f"Client did not contact local model in {meta}; inspect stderr.txt")
    if any(kind in ("local-socket","local-http") and "127.0.0.1:8097" not in address for kind,address in rec["routes"]):
        raise RuntimeError("Unexpected model route")
    rec.update({"public_check":final,"elapsed":round(elapsed,3),"cap":seconds,"within_budget":elapsed<=seconds,
                "receipt":receipt(rec["final"]),"history":m.history,"slot_clear":slot})
    if rec["exit"] not in (0,55) and not rec["final"]:
        err=(meta/"stderr.txt").read_text(encoding="utf-8",errors="replace")
        if not rec["tools"] and not rec["timeout"]:raise RuntimeError(f"Client transport/configuration failure: {err[-500:]}")
    return rec

def assess(grader,name,spec,box,pristine,record,initial,which,outbox):
    raw=content_of(box/spec["target"]);before=content_of(pristine/spec["target"])
    physical=raw is not None and raw!=before
    within=initial["within_budget"] and record["within_budget"]
    accepted=physical and within and (which!="checked" or record["public_check"]["pass"])
    if accepted:
        outbox.mkdir(parents=True,exist_ok=True);(outbox/spec["target"]).write_bytes(raw)
    source={p.name:p.read_text(encoding="utf-8") for p in (pristine/"sources").glob("*.md")}
    grade=grader.hidden(name,spec,source,raw)
    valid=bool(physical and within and record["public_check"]["pass"] and grade["pass"])
    prior=0 if which=="first" or record is initial else record["elapsed"]
    steps=[initial] if which=="first" or record is initial else [initial,record]
    calls=[c for s in steps for c in s["tools"]]
    return {"released":accepted,"changed_target":physical,"strict_success":accepted and valid,"wrong_release":accepted and not valid,
        "withheld":which=="checked" and not accepted,"public_pass":record["public_check"]["pass"],"grade":grade,
        "final_receipt":record["receipt"],"unsupported_model_done":record["receipt"]=="DONE" and not valid,
        "artifact_sha256":digest(raw) if raw is not None else None,"integrity_changes":record["public_check"]["other_changes"],
        "seconds":round(initial["elapsed"]+prior,3),"tokens":sum(s["tokens"] for s in steps),
        "tool_calls":len(calls),"checker_reads":sum(c["tool"]=="read_file" and "CHECKS.json" in c["file"] for c in calls),
        "client_invocations":len(steps),"timed_out":any(s["timeout"] for s in steps),"within_budget":within,
        "individual_story":[s["final"] for s in steps],"tool_trace":calls,
        "accepted_early":which=="checked" and record is initial}

def one(grader,case,design):
    home=LAB/case;home.mkdir(parents=True,exist_ok=True)
    result=home/"result.json"
    if result.exists():return load(result)
    pristine=home/"pristine"
    if not pristine.exists():spec=materialize(case,pristine)
    else:spec=public_case(case)
    def paths(label):
        code=hashlib.sha256(("site7312|"+case+"|"+label).encode()).hexdigest()[:12]
        return home/("desk-"+code),home/("log-"+code),home/(label+".json")
    a,al,af=paths("first")
    if af.exists():first=load(af)
    else:
        if a.exists():raise RuntimeError(f"Uncheckpointed first stage: {a}")
        shutil.copytree(pristine,a);first=stage(grader,spec,pristine,a,al,FIRST,INITIAL_SECONDS,12);put_json(af,first)
    arms={}
    print(case,"first",first["public_check"]["pass"],first["receipt"],first["elapsed"],flush=True)
    sequence=["review","checked"] if case in design["review_first_for"] else ["checked","review"]
    for arm in sequence:
        if arm=="checked" and first["public_check"]["pass"] and first["within_budget"]:
            arms[arm]=(a,first);continue
        b,bl,bf=paths(arm)
        if bf.exists():rec=load(bf)
        else:
            if b.exists():raise RuntimeError(f"Uncheckpointed review stage: {b}")
            shutil.copytree(a,b)
            message=REVIEW+"\n\nPrior assistant receipt:\n"+first["final"][-700:]
            if arm=="checked":message+="\n\nThe saved first revision did not clear the public gate. Here is the measured result for it:\n"+public_summary(first["public_check"])
            rec=stage(grader,spec,pristine,b,bl,message,REVIEW_SECONDS,10);put_json(bf,rec)
        arms[arm]=(b,rec)
        print(case,arm,rec["public_check"]["pass"],rec["receipt"],rec["elapsed"],flush=True)
    # Hidden grading begins only after both branches have finished.
    scores={"first":assess(grader,case,spec,a,pristine,first,first,"first",home/"outbox/first")}
    for arm in ("review","checked"):
        b,rec=arms[arm];scores[arm]=assess(grader,case,spec,b,pristine,rec,first,arm,home/"outbox"/arm)
    payload={"case":case,"kind":spec["kind"],"scores":scores,"completed_utc":now()}
    put_json(result,payload)
    print(case,"hidden outcome",[(k,v["strict_success"],v["grade"]["correct"],v["grade"]["total"]) for k,v in scores.items()],flush=True)
    return payload

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--freeze",action="store_true");ap.add_argument("--case",choices=CASES);args=ap.parse_args()
    path=freeze()
    if args.freeze:print(path);return
    with no_proxy() as s:
        model=s.get(URL+"/v1/models",timeout=5).json()["data"][0]
        if model["id"]!="qwen4-local" or model["meta"]["n_ctx"]!=24576:raise RuntimeError("Expected the controlled 24,576-token local serving profile")
    design=load(path);grader=Checks()
    for nm in ([args.case] if args.case else CASES):one(grader,nm,design)

if __name__=="__main__":main()
