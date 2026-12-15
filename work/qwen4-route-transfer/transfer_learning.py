"""Fit a small routing policy to observed job utility and lock source-grounded lessons."""
import argparse
import json
import math
from pathlib import Path
import numpy as np
import study as st
import analyse
import request_grade
import route_policy as rp
from assistant_runtime import visible_manifest,digest

RIDGE=12.0
def feature_row(q,inv):
    x=rp.signals(q,inv)
    return [float(x[k]) for k in sorted(x)]

def utility(r):
    g=r["request_grade"]
    return (100.0*g["pass"]-.20*r["wall_s"]-12.0*g["avoidable_questions"]
            -35.0*bool(g["unrequested_writes"] or g["premature_write"]))

def fit(cases):
    x=np.array([z["features"] for z in cases],dtype=float)
    y=np.array([z["utility"] for z in cases],dtype=float)
    mean=x.mean(axis=0);sd=x.std(axis=0);sd[sd<.05]=1.
    xx=(x-mean)/sd;ym=y.mean(axis=0)
    coef=np.linalg.solve(xx.T@xx+RIDGE*np.eye(xx.shape[1]),xx.T@(y-ym))
    return {"routes":list(rp.ROUTES),"means":mean.tolist(),"scale":sd.tolist(),"base":ym.tolist(),"coefficients":coef.T.tolist(),"training_jobs":len(cases),"ridge":RIDGE}

def predict(model,features):
    z=[(x-b)/s for x,b,s in zip(features,model["means"],model["scale"])]
    scores=[b+sum(w*v for w,v in zip(coef,z)) for b,coef in zip(model["base"],model["coefficients"])]
    return model["routes"][max(range(len(scores)),key=lambda i:scores[i])]

def family(question,inventory):
    x=rp.signals(question,inventory)
    if x["save"] or x["choice"]:return "actions"
    if x["source"] or x["authority"]:return "evidence"
    if x["math"] or x["digits"]:return "numbers"
    return "actions"

def instructions():
    dest=st.OUT/"learning-design.json"
    if dest.exists():raise FileExistsError(dest)
    st.put(dest,{"frozen_utc":st.now(),"code_sha256":st.filehash(Path(__file__)),
     "policy":"Ridge regression with lambda 12 predicts four action utilities using only the same question/manifest features available at deployment. Fit on primary paired observations with project-fold validation. No job type, filename-specific learned ID, examiner, held-out answer or protected cue. One hundred points for completion, minus 0.20 per wall second, 12 per avoidable intervention and 35 for unintended or prematurely authorized writes.",
     "lesson_selection":"After primary and long probes, rank primary families by trouble under the winning fixed route, with direct failures as tiebreaker. Actions covers brief/delivery, numbers covers reasoning, evidence covers cross-source tasks. Teach the leading two using source-checked public examples from unrelated documents or tool families. At inference, one terse example is selected from the two active families by request features. Compare learned versus the identical learned route with this extra context.",
     "primary_vs_replication":"Primary becomes development data only after its frozen experiment has finished. All 16 replication jobs were committed by content hash before primary; no replication outcome is used to choose features, labels, examples, coefficients, or routes. Report separately.",
     "public_data":"Read a bounded training-only sample of When2Call, TAT-QA and QASPER where accessible; select benign samples only. Keep component licenses and source hashes. Use the six checked teacher examples as compatible backups or transfer examples. Additional external diagnostics, if run, are reported separately."})

def diagnose():
    st.validated()
    assert (st.OUT/"long-results.json").is_file()
    rows,_=analyse.audited_rows("primary");stats=st.get(st.OUT/"primary-scorecard.json")
    labels={"reason":"numbers","evidence":"evidence","brief":"actions","deliver":"actions"}
    failures={k:[0,0,0] for k in ("actions","evidence","numbers")}
    jobs={}
    for a,p,c in st.items():
        if p["split"]=="primary":jobs[st.key(p,c)]=(p,c)
    cases=[]
    by={(r["job"],r["arm"]):r for r in rows}
    for k,(p,c) in sorted(jobs.items()):
        f=failures[labels[c["type"]]];f[0]+=not by[k,stats["fixed_winner"]]["request_grade"]["pass"]
        f[1]+=not by[k,"direct"]["request_grade"]["pass"];f[2]+=1
        cases.append({"job":k,"project":p["name"],"features":feature_row(c["question"],visible_manifest(p["files"])),
                      "utility":[utility(by[k,a]) for a in rp.ROUTES]})
    # Compare family failure rates, so the combined action bucket's larger sample does not dominate.
    ranked=sorted(failures,key=lambda k:(-failures[k][0]/failures[k][2],-failures[k][1]/failures[k][2],k))
    model=fit(cases)
    folds=[]
    for proj in sorted({z["project"] for z in cases}):
        m=fit([z for z in cases if z["project"]!=proj])
        for z in cases:
            if z["project"]==proj:
                route=predict(m,z["features"]);r=by[z["job"],route]
                folds.append({"job":z["job"],"route":route,"observed_pass":r["request_grade"]["pass"],"paired_s":r["wall_s"]})
    st.put(st.OUT/"route-coefficients.json",model)
    st.put(st.OUT/"primary-diagnosis.json",{"utc":st.now(),"reference":stats["fixed_winner"],"families":failures,
          "columns":["incomplete under fixed winner","incomplete under direct","jobs"],"rank":ranked,"active_families":ranked[:2],
          "primary_project_fold_replay":folds,"train_rows":cases})

def lock():
    assert st.get(st.OUT/"learning-design.json")["code_sha256"]==st.filehash(Path(__file__))
    assert not list((st.HERE/"runs"/"replication").glob("*/*/receipt.json"))
    data=st.get(st.OUT/"curriculum-lessons.json");d=st.get(st.OUT/"primary-diagnosis.json")
    assert all(data["families"][k] for k in d["active_families"])
    st.put(st.OUT/"replication-lock.json",{"utc":st.now(),"source_hashes":{k:st.filehash(st.OUT/k) for k in ("learning-design.json","route-coefficients.json","primary-diagnosis.json","curriculum-lessons.json","fixtures.json","primary-scorecard.json","long-results.json")},
          "selection_code":st.filehash(Path(__file__)),"cpu_features":sorted(rp.signals("",[])),"selected_families":d["active_families"]})

def locked():
    locked_info=st.get(st.OUT/"replication-lock.json")
    assert locked_info["selection_code"]==st.filehash(Path(__file__))
    assert all(st.filehash(st.OUT/name)==h for name,h in locked_info["source_hashes"].items())
    model=st.get(st.OUT/"route-coefficients.json");data=st.get(st.OUT/"curriculum-lessons.json")
    active=set(locked_info["selected_families"])
    def choose(q,inventory):return predict(model,feature_row(q,inventory))
    def teach(q,inventory):
        f=family(q,inventory)
        if f not in active:return ""
        examples=data["families"][f];item=examples[int(digest(q)[:12],16)%len(examples)]
        return item["lesson"]
    return choose,teach

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("design","fit","lock"));stage=p.parse_args().stage
    ({"design":instructions,"fit":diagnose,"lock":lock}[stage])()
