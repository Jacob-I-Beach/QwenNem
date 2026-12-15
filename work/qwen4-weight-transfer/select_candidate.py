"""Select the nonzero export on development validation, before opening the sealed exams."""
import json
import math
from collections import defaultdict
from pathlib import Path
import shutil
import time
import numpy as np
from study import HERE,OUT,ROOT,TARGET,capture,gpu_slot,get,put,sha
from prepare_data import readlines

def summarize(items,meta):
    loss=defaultdict(list);top=0;positions=0
    for r in items:
        loss[meta[r["id"]]["family"]].append(r["mean_nll"])
        top+=r["top_correct"];positions+=r["scored"]
    return {"family_balanced_mean_nll":float(np.mean([np.mean(v) for v in loss.values()])),
            "item_mean_nll":float(np.mean([v["mean_nll"] for v in items])),
            "by_family":{k:float(np.mean(v)) for k,v in sorted(loss.items())},
            "target_top1":top,"positions":positions,"items":len(items)}

def main():
    fit=HERE/"fit";val=fit/"validation.jsonl";meta={r["id"]:r for r in readlines(val)}
    groups=get(OUT/"training.json")["groups"]
    grouped=[r for g in groups for r in readlines(HERE/"captures"/g/"items.jsonl") if r["id"] in meta]
    assert len(grouped)==len(meta)
    scores={"unchanged":summarize(grouped,meta)}
    with gpu_slot("development-exports"):
        for name in ("quarter","half","full"):
            d=fit/("native-"+name)
            capture(val,d,sample=False,binding=fit/name/"binding.json")
            rows=readlines(d/"items.jsonl")
            assert {r["id"]:r["scored"] for r in rows}=={r["id"]:r["scored"] for r in grouped}
            scores[name]=summarize(rows,meta)
            print("native validation",name,scores[name]["family_balanced_mean_nll"],flush=True)
    # Smaller scale breaks ties. Always evaluate a real candidate; the original is still eligible as the daily choice.
    label=min(("quarter","half","full"),key=lambda n:scores[n]["family_balanced_mean_nll"])
    s=get(OUT/"training.json");candidate=OUT/"candidate";candidate.mkdir(exist_ok=True)
    for n in ("mixer.q8","binding.json"):shutil.copy2(fit/label/n,candidate/n)
    copied=get(candidate/"binding.json");assert copied["tensors"][TARGET]["dims"]==[256,8192]
    with np.load(fit/"factors.npz") as f:
        np.savez(candidate/"low-rank-factors.npz",A=f["A"],B=f["B"]*s["exports"][label]["scale"])
    sources=get(ROOT/"outputs/Qwen4-RTX4060-128K-results.json")["weights"]
    put(OUT/"native-validation.json",scores)
    put(OUT/"candidate-lock.json",{"frozen_epoch":time.time(),"selected":label,"native_validation_nll":scores[label]["family_balanced_mean_nll"],
        "baseline_native_nll":scores["unchanged"]["family_balanced_mean_nll"],"scale":s["exports"][label]["scale"],
        "rank":4,"native_tensor":TARGET,"candidate_sha256":sha(candidate/"mixer.q8"),"base_tensor_sha256":sha(HERE/"initial/mixer.q8"),
        "original_shards":sources["file_sha256"],"checkpoint_revision":sources["revision"],"quant":sources["quant"],
        "holdout_seal_sha256":sha(HERE/"holdout/seal.json"),"training_report_sha256":sha(OUT/"training.json"),
        "development_examples":{g:sha(HERE/"prepared"/(g+".jsonl")) for g in groups},"protocol_sha256":sha(HERE/"protocol.md")})
    print("Frozen candidate",label,sha(candidate/"mixer.q8"),flush=True)

if __name__=="__main__":main()
