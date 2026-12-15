"""An answer-only, native numeric-output follow-up on an observed delivery failure."""
import json
from pathlib import Path
import assistant_runtime as ag
import native_json
import reply_format
import request_grade
import study as st
from workspace_tools import query_tables

def cases():
    primary=[r for r in st.items() if r[2]["id"]=="kelp-olive-walkups"]
    others=[r for r in st.items() if r[1]["split"]=="replication" and r[2]["type"]=="reason" and r[2]["format"]=="scalar" and not r[2].get("clarification")]
    return primary+sorted(others,key=lambda r:r[1]["name"])

def lock():
    dest=st.OUT/"numeric-output-design.json"
    if dest.exists():raise FileExistsError(dest)
    selected=cases();_,p,c=selected[0]
    sql="SELECT SUM(certified_seats - paid_stubs + returned_paid - guest_stubs - 3) AS walkups FROM door_count WHERE slot IN ('FR-B','FR-C')"
    checked=query_tables(sql,p["files"]);assert checked["rows"]==[(19,)] and c["answer"]==19
    st.put(dest,{"utc":st.now(),"sha256":st.filehash(Path(__file__)),"selected":[st.key(p,c) for _,p,c in selected],
        "trigger":"All four fixed routes calculated 19 for the same primary film-admissions question and returned a unit-bearing phrase. The conservative formatter kept it because the marked phrase was neither an isolated number nor a complete JSON object. The project score remains a failure.",
        "source_check":{"sources":["friday-board.txt","door-card.md","door-count.csv"],"sqlite":sql,"observed":checked},
        "method":"Compare high-thinking, answer-only generation versus the same prompt with native numeric JSON Schema. Use a generic number type with no value, minimum, or expected precision bound. Include the primary diagnostic and all eligible unrelated scalar-reasoning questions from the replication projects. This supplementary study was designed after primary and while replication execution was underway. It does not alter the project scores. Check whether syntax enforcement also preserves the correct numeric value."})

def run():
    d=st.get(st.OUT/"numeric-output-design.json");assert d["sha256"]==st.filehash(Path(__file__))
    if (st.OUT/"numeric-output-results.json").is_file():return
    rows=[]
    with st.laboratory("numeric-output") as client:
        typed=native_json.formatted(client.base,{"type":"json_schema","json_schema":{"name":"result","strict":True,"schema":{"type":"number"}}})
        for i,(a,p,c) in enumerate(cases()):
            packet,_=ag.assemble(c["question"],p["files"],"think")
            msgs=[{"role":"system","content":"Answer from the supplied project and return the requested number."},{"role":"user","content":packet}]
            for arm in (("ordinary","number_schema") if i%2==0 else ("number_schema","ordinary")):
                endpoint=client if arm=="ordinary" else typed;endpoint.reset()
                try:
                    ans,m=endpoint.chat(msgs,[],True,1000,180);raw=ans.get("content") or ""
                except Exception as exc:m={"finish":"error","error":str(exc)[:250],"wall_s":None};raw=""
                visible,mode=reply_format.render(c["question"],raw,p["files"])
                try:number=type(json.loads(raw)) in (int,float)
                except (ValueError,TypeError):number=False
                rows.append({"job":st.key(p,c),"split":p["split"],"arm":arm,"gold":c["answer"],"raw":raw[:1200],"pure_number":number,
                    "correct_raw":m.get("finish") not in ("length","error") and request_grade.artifact_matches(raw,c),
                    "correct_rendered":m.get("finish") not in ("length","error") and request_grade.artifact_matches(visible,c),"metadata":m})
    st.put(st.OUT/"numeric-output-results.json",{"utc":st.now(),"trials":rows})

if __name__=="__main__":
    import sys
    lock() if sys.argv[1]=="lock" else run()
