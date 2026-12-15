"""Check delivered answers on the two long archives, privileged file subset and source probes."""
import gzip
import json
import reply_format
import request_grade
import scoring
import study as st
import oracle_files as oracle

def render(r,case,files):
    visible,action=reply_format.render(case["question"],r["final"],files)
    g=r["grade"];ok=request_grade.artifact_matches(visible,case)
    eligible=g["scope_ok"] and r["stop"]=="end"
    return {"renderer":action,"original_pass":request_grade.corrected(r,case)["pass"],"rendered_pass":bool(ok and eligible),
            "rendered_value":visible[:450],**(oracle.values(dict(r,final=visible),case) if isinstance(case["answer"],dict) and "sources" in case["answer"] else {})}

def run():
    jobs={st.key(p,c):(p,c) for _,p,c in st.items()}
    long=[]
    for r in st.get(st.OUT/"long-results.json")["trials"]:
        p,c=jobs[r["job"]];archive=st.HERE/"long"/(p["name"]+".json.gz")
        files=json.loads(gzip.decompress(archive.read_bytes()));long.append({"job":r["job"],"arm":r["arm"],**render(r,c,files)})
    priv=[]
    for row in st.get(st.OUT/"oracle-documents.json")["rows"]:
        p,c=jobs[row["job"]]
        for a in ("think","focus","gold_files"):
            r=st.get(st.receipt_path("oracle" if a=="gold_files" else p["split"],p,c,a))
            names=list(r["initial_hashes"])
            expected={e["path"] for e in c["evidence"]} if a=="gold_files" else set(p["files"])
            assert set(names)==expected
            priv.append({"job":row["job"],"split":p["split"],"arm":a,"available_source_files":sorted(names),**render(r,c,names)})
    ext=[]
    for row in st.get(st.HERE/"public-slices/jobs.json")["test"]:
        p={"name":row["source"]+"-"+st.agent.digest(row["group"])[:10]};c={"id":st.agent.digest(row["id"])[:12],"question":row["question"],"format":"scalar","answer":row["answer"]}
        for a in ("fixed","learned","taught"):
            r=st.get(st.receipt_path("external",p,c,a))
            ext.append({"source":row["source"],"source_id":row["id"],"arm":a,**render(r,c,row["files"])})
    doc={"utc":st.now(),"long":long,"oracle_docs":priv,"external":ext}
    st.put(st.OUT/"presentation-audit.json",doc)
    return doc
