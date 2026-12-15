"""Publish the exact training inputs, licenses, data checks and native loss diagnostics."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import zipfile
import numpy as np
from study import HERE,OUT,ROOT,get,put,sha
from prepare_data import readlines

def main():
    tr=get(OUT/"training.json");lock=get(OUT/"candidate-lock.json")
    rows=[r for group in tr["groups"] for r in readlines(HERE/"prepared"/(group+".jsonl"))]
    assert len(rows)==141 and len({r["id"] for r in rows})==len(rows)
    train=[r for r in rows if r["split"]=="train"];val=[r for r in rows if r["split"]=="validation"]
    assert len(train)==104 and len(val)==37
    content={}
    for name,rr in [("train.jsonl",train),("validation.jsonl",val)]:
        content[name]="".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rr).encode()
    for group,files in {"teaching":["README.md","validation-report.json","scenarios.json","verify_corpus.py","build_corpus.py"],
                        "public-replay":["README.md","audit.json","audit-sciq.json","build_replay.py","sciq_addendum.py","verify_replay.py"],
                        "teacher-panel":["README.md","provenance.json","verify_panel.py"]}.items():
        for n in files:
            p=HERE/group/n
            if p.is_file():content[group+"/"+n]=p.read_bytes()
    content["README.md"]=("""# Student R1 development data

The merged training file contains 104 examples. The separate 37 examples were used for development selection. Each row retains its source, family, target and verification method. Some include a checked incorrect alternative. The teacher-generated OpenMathReasoning targets are published final answers, with original attribution and independent mathematical checks. No new test-project inputs or answers are included here.

The SciQ examples are attributed CC BY-NC 3.0 and were included for this noncommercial personal research run. Preserve the dataset-specific terms and provenance before reusing this mixture. The three source directories contain attribution and verification notes. Some reproduction utilities reference original snapshots and other project-local fixtures in the research workspace.
""").encode()
    payload={name:hashlib.sha256(blob).hexdigest() for name,blob in content.items()}
    content["sha256.json"]=json.dumps(payload,indent=2).encode()
    with zipfile.ZipFile(OUT/"teaching-data.zip","w",zipfile.ZIP_DEFLATED) as z:
        for n,b in sorted(content.items()):z.writestr(n,b)
    vrows={r["id"]:r for r in val}
    base={(r["id"],r["j"]):r for group in tr["groups"] for r in readlines(HERE/"captures"/group/"positions.jsonl") if r["id"] in vrows}
    cand={(r["id"],r["j"]):r for r in readlines(HERE/"fit"/("native-"+lock["selected"])/"positions.jsonl")}
    assert set(base)==set(cand)
    grouped=defaultdict(list)
    for key,b in base.items():
        c=cand[key];kind="end_token" if b["target"]==248046 else "first_token" if b["j"]==0 else "interior"
        stat=(b["nll"],c["nll"],b["target"]==b["top"],c["target"]==c["top"])
        grouped[kind].append(stat)
        grouped["source_"+vrows[key[0]]["origin_group"]].append(stat)
    out={k:{"positions":len(v),"base_mean_nll":float(np.mean([x[0] for x in v])),"candidate_mean_nll":float(np.mean([x[1] for x in v])),
            "base_top1":sum(x[2] for x in v),"candidate_top1":sum(x[3] for x in v)} for k,v in grouped.items()}
    put(OUT/"development-diagnostics.json",{"scope":"Position-weighted slices of the same validation set used for selection; independent project transfer is scored elsewhere.",
        "metrics":out,"training_by_source":dict(Counter(r["origin_group"] for r in train)),
        "validation_by_source":dict(Counter(r["origin_group"] for r in val)),"teaching_zip_sha256":sha(OUT/"teaching-data.zip")})
    print("Published exact train/validation data, source notes and position-level diagnostic totals.")

if __name__=="__main__":main()
