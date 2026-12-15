"""Privileged evidence diagnostic, never an inference route or training feature."""
import argparse
from pathlib import Path
import assistant_runtime as ag
import request_grade
import scoring
import study as st

def values(r,c):
    try:pred=ag.decode(r["final"])
    except (ValueError,TypeError):return {"values":False,"source_set":False}
    gold=c["answer"]
    if not isinstance(gold,dict) or not isinstance(pred,dict) or "sources" not in gold:return {"values":False,"source_set":False}
    return {"values":scoring.value_ok({k:v for k,v in pred.items() if k!="sources"},{k:v for k,v in gold.items() if k!="sources"}),
            "source_set":scoring.value_ok(pred.get("sources"),gold["sources"],"sources")}

def freeze():
    dst=st.OUT/"oracle-documents-design.json"
    if dst.exists():raise FileExistsError(dst)
    st.put(dst,{"utc":st.now(),"hash":st.filehash(Path(__file__)),"purpose":"Separate document selection from downstream reading on all twelve synthesis questions, after the unprivileged experiments. Supply every complete source file identified by the examiners, without labeled spans or answers, to the high-thinking model. All other files are absent in this privileged diagnostic. Report non-citation values and source sets separately because removing distractors partly reveals the citations. This condition never selects a production route, fits weights or enters a headline baseline."})

def run():
    assert st.get(st.OUT/"oracle-documents-design.json")["hash"]==st.filehash(Path(__file__))
    rows=[]
    with st.laboratory("oracle-documents") as client:
        for author,p,c in sorted(st.items(),key=lambda x:st.key(x[1],x[2])):
            if c["type"]!="evidence":continue
            paths=sorted({e["path"] for e in c["evidence"]})
            sources={path:p["files"][path] for path in paths};project=dict(p,files=sources)
            r=st.one(client,"oracle",author,project,c,"gold_files","think")
            row={"job":st.key(p,c),"split":p["split"],"gold_files":paths,"gold_only_document_count":len(paths),"original_document_count":len(p["files"])}
            for arm in ("think","focus","gold_files"):
                z=r if arm=="gold_files" else st.get(st.receipt_path(p["split"],p,c,arm))
                row[arm]={**values(z,c),"job_pass":request_grade.corrected(z,c)["pass"],"seconds":z["wall_s"]}
            rows.append(row)
    st.put(st.OUT/"oracle-documents.json",{"rows":rows,"utc":st.now(),"summary":{k:{m:sum(r[k][m] for r in rows) for m in ("values","source_set","job_pass")} for k in ("think","focus","gold_files")}})

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("lock","run"));v=p.parse_args().stage
    freeze() if v=="lock" else run()
