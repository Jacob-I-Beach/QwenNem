"""Paired source-native diagnostics on public rows excluded from the new teacher examples."""
import argparse
from collections import defaultdict
import re
import study as st
import analyse
import request_grade
import transfer_learning as learning
from assistant_runtime import visible_manifest

def run():
    boot=st.get(st.OUT/"source-rows-lock.json");assert boot["data_sha256"]==st.filehash(st.HERE/"public-slices/jobs.json")
    chooser,teach=learning.locked();original=st.get(st.HERE/"public-slices/jobs.json")
    correction=st.get(st.OUT/"source-attribution-correction.json")
    corrected_path=st.HERE/"public-slices/jobs-attributed.json"
    assert correction["corrected_data_sha256"]==st.filehash(corrected_path)
    data=st.get(corrected_path)
    assert all([{k:v for k,v in r.items() if k!="credit"} for r in data[s]]==[{k:v for k,v in r.items() if k!="credit"} for r in original[s]] for s in ("dev","test"))
    best=st.get(st.OUT/"primary-scorecard.json")["fixed_winner"]
    records=[];tasks=sorted(data["test"],key=lambda t:st.agent.digest("external/order/"+t["id"]))
    with st.laboratory("public-diagnostics") as client,st.telemetry("public-diagnostics"):
        for i,row in enumerate(tasks):
            case={"id":st.agent.digest(row["id"])[:12],"type":row["type"],"format":"scalar","question":row["question"],
                  "answer":row["answer"],"evidence":[]}
            project={"name":row["source"]+"-"+st.agent.digest(row["group"])[:10],"files":row["files"]}
            arms=["fixed","learned","taught"];arms=arms[i%3:]+arms[:i%3]
            for arm in arms:
                note=teach(case["question"],visible_manifest(row["files"])) if arm=="taught" else ""
                receipt=st.one(client,"external","public-source",project,case,arm,best if arm=="fixed" else "learned",chooser,note)
                g=request_grade.corrected(receipt,case)
                records.append({"source":row["source"],"source_id":row["id"],"source_group":row["group"],"arm":arm,"route":receipt["route"],
                        "lesson_attached":bool(note),"pass":g["pass"],"answer_ok":g["answer_ok"],"wall_s":receipt["wall_s"],
                        "tokens":receipt["tokens"],"avoidable":g["avoidable_questions"],"stop":receipt["stop"],
                        "answer":receipt["final"][:350],"expected":row["answer"],"changed_files":sorted(receipt["changed"]),
                        "input_hash":receipt["packet_sha256"],"workspace_hashes_verified":receipt["initial_hashes"]=={k:st.agent.digest(v) for k,v in row["files"].items()} })
    group=defaultdict(list)
    for r in records:group[r["source"],r["arm"]].append(r)
    summaries={s:{a:{"n":len(g),"pass":sum(r["pass"] for r in g),"seconds":sum(r["wall_s"] for r in g),"lessons":sum(r["lesson_attached"] for r in g)}
                 for (ss,a),g in group.items() if ss==s} for s in sorted({r["source"] for r in records})}
    st.put(st.OUT/"public-diagnostics.json",{"utc":st.now(),"comparative_control":best,"metrics":summaries,"trials":records,
          "limitations":"Four private-study items per source. When2Call uses official held-out MCQ labels, and its teaching examples use separate SFT records. TAT-QA and QASPER use source training-split packets held aside from teaching. These samples can be familiar from pretraining. TAT-QA answers were independently recomputed. QASPER uses yes/no/insufficient answers and a separate source-only label sensitivity."})
    print("Public diagnostic scores",summaries,flush=True)

if __name__=="__main__":run()
