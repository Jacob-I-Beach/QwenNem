"""Score frozen visible answers and saved files. Keep the source exam outside the student's workspace."""
from pathlib import Path
import hashlib
import hmac
import json
import os
import random
import subprocess
import sys
from study import HERE,OUT,ROOT,get,put,sha

def allcases():
    rows=get(HERE/"holdout/public.json")
    return rows if isinstance(rows,list) else rows["cases"]

def data(arm,mode,cs):
    rows=[]
    for c in cs:
        if mode=="raw" and not c["self_contained"]:continue
        r=get(HERE/"evaluation"/arm/(c["id"]+"-"+mode+".json"))
        if mode=="raw":
            row={k:r[k] for k in ("id","reply","ended","elapsed_s")}
        else:
            assert r["weight_arm"]==arm and r["native_api_session"] and r["initial_files"]==c["files"]
            row={k:r[k] for k in ("id","reply","files","ended","elapsed_s")}
        rows.append(row)
    return rows

def blind(cs):
    dest=HERE/"blind-eval";dest.mkdir(exist_ok=True)
    salt=dest/"salt"
    if not salt.exists():salt.write_bytes(os.urandom(32))
    key=salt.read_bytes();mapping={};rows=[]
    for mode in ("agent","raw"):
        for arm in ("base","candidate"):
            for r in data(arm,mode,cs):
                k=hmac.new(key,(arm+"|"+mode+"|"+r["id"]).encode(),hashlib.sha256).hexdigest()[:16]
                mapping[k]=[arm,mode,r["id"]]
                files=r.get("files",{})
                rows.append({"response_id":k,"mode":mode,"case_id":r["id"],"reply":r["reply"],
                             "changed_files":{n:files["after"].get(n) for n in files.get("changed",[])}})
    random.Random(78192).shuffle(rows)
    put(dest/"mapping.json",mapping);put(dest/"packet.json",rows)
    print("Wrote 24 blinded response records",flush=True)

def score(cs):
    bridge=HERE/"scoring-support/bridge.py";grader=HERE/"holdout/grade.py";d=HERE/"scores";d.mkdir(exist_ok=True)
    for check in ("verify","self-test"):
        subprocess.run([sys.executable,"-B",str(grader),check],cwd=grader.parent,check=True,stdout=subprocess.DEVNULL)
    out={}
    for arm in ("base","candidate"):
        out[arm]={}
        for mode in ("agent","raw"):
            rows=data(arm,mode,cs);file=d/(arm+"-"+mode+".json");put(file,rows)
            folder=d/(arm+"-"+mode)
            subprocess.run([sys.executable,"-B",str(bridge),"score","--mode",mode,"--native",str(file),"--outdir",str(folder),"--wall-limit-s","90"],
                           cwd=bridge.parent,check=True,stdout=subprocess.DEVNULL)
            scores=get(folder/"scores.json")
            if isinstance(scores,dict):scores=scores.get("rows",scores.get("scores",[]))
            by={r["id"]:r for r in rows}
            vals=[]
            for s in scores:
                if not s["eligible"]:continue
                r=by[s["id"]];q=(s["whole_agent_task"] if mode=="agent" else s["content_and_form"])
                vals.append({**s,"elapsed_s":r["elapsed_s"],"ended":r["ended"],
                             "completed_in_time":bool(q and r["ended"] and r["elapsed_s"]<=90.01)})
            assert len(vals)==(8 if mode=="agent" else 4)
            out[arm][mode]={"n":len(vals),"substantive":sum(v["substantive"] is True for v in vals),
                            "content_and_form":sum(v["content_and_form"] is True for v in vals),
                            "complete":sum(v["completed_in_time"] for v in vals),
                            "elapsed_s":round(sum(v["elapsed_s"] for v in vals),3),"rows":vals}
        out[arm]["retention"]=get(HERE/"evaluation"/("long-"+arm+".json"))
    pairs={}
    for mode in ("agent","raw"):
        a={r["id"]:r for r in out["base"][mode]["rows"]};b={r["id"]:r for r in out["candidate"][mode]["rows"]}
        pairs[mode]={"gained":[x for x in a if not a[x]["completed_in_time"] and b[x]["completed_in_time"]],
                     "lost":[x for x in a if a[x]["completed_in_time"] and not b[x]["completed_in_time"]]}
    put(OUT/"transfer-results.json",{"arms":out,"paired":pairs,"candidate_sha256":get(OUT/"candidate-lock.json")["candidate_sha256"]})
    print("Transfer",[(k,out[k]["raw"]["complete"],out[k]["agent"]["complete"]) for k in out])

if __name__=="__main__":
    cs=allcases();blind(cs);score(cs)
