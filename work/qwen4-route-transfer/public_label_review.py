"""Report released versus independently defensible public answers with shared task outcomes."""
from decimal import Decimal,InvalidOperation
import json
from pathlib import Path
import reply_format
import scoring
import study as st

def run():
    w=st.HERE/"public-review";audit=st.get(w/"sensitivity.json")
    lock=st.get(st.OUT/"source-rows-lock.json")
    assert audit["final_selection_sha256"]==lock["data_sha256"],(audit["final_selection_sha256"],lock["data_sha256"])
    choices={r["id"]:r for r in audit["items"]};tasks=st.get(st.HERE/"public-slices/jobs-attributed.json")
    results=[];counts={}
    for t in tasks["test"]:
        v=choices[t["id"]];case={"id":st.agent.digest(t["id"])[:12],"format":"scalar","question":t["question"]}
        p={"name":t["source"]+"-"+st.agent.digest(t["group"])[:10]}
        for a in ("fixed","learned","taught"):
            r=st.get(st.receipt_path("external",p,case,a));answer,how=reply_format.render(t["question"],r["final"],t["files"])
            eligible=r["grade"]["scope_ok"] and r["stop"]=="end"
            def score(options):
                return bool(eligible and any(scoring.matches(answer,dict(case,answer=(float(z) if t["source"]=="tat" else z))) for z in options))
            official=score([t["answer"]]);source=score(v["source_only_defensible"]);broad=score(v["published_or_defensible"])
            results.append({"source_id":t["id"],"source":t["source"],"arm":a,"delivered_official":official,"source_only":source,
                  "published_or_defensible":broad,"alternatives":v["published_or_defensible"],"renderer":how})
            group=counts.setdefault(t["source"],{}).setdefault(a,{"n":0,"official":0,"source_only":0,"published_or_defensible":0})
            group["n"]+=1;group["official"]+=official;group["source_only"]+=source;group["published_or_defensible"]+=broad
    st.put(st.OUT/"public-label-sensitivity.json",{"utc":st.now(),"selection_sha256":lock["data_sha256"],"metrics":counts,"trials":results,
            "review":audit,"scope":"Read-only review done before viewing student answers. Official source scores are retained. The source-only and inclusive interpretations are reported separately. A broad allowable set can make a question nondiscriminating."})
    examples=[json.loads(x) for x in (st.OUT/"public-teacher-examples.jsonl").read_text(encoding="utf8").splitlines()]
    unique=[x for x in examples if len(choices[x["id"]]["source_only_defensible"])==1 and len(choices[x["id"]]["published_or_defensible"])==1]
    (st.OUT/"reviewed-public-training-slice.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in unique),encoding="utf8")
    return counts
