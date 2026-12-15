"""Secondary evidence-content accounting; never used to choose or deliver an answer."""
import json
from pathlib import Path
import reply_format
import scoring
import study as st

def fields(text,expected):
    found=reply_format.json_objects(text,"{")
    forms={json.dumps(o,sort_keys=True,ensure_ascii=False) for o in found}
    if len(forms)!=1:return {"unique_object":False,"all_named_values":False,"source_set":False,"all_named_values_and_sources":False,"role_map":None,"extra_fields":[]}
    obj=found[0]
    if not isinstance(obj,dict):return {"unique_object":False,"all_named_values":False,"source_set":False,"all_named_values_and_sources":False,"role_map":None,"extra_fields":[]}
    values=all(k in obj and scoring.value_ok(obj[k],v,k) for k,v in expected.items() if k!="sources")
    sources=obj.get("sources");mapping=sources if isinstance(sources,dict) else None
    ids=list(sources.values()) if mapping is not None else sources
    source_ok=scoring.value_ok(ids,expected.get("sources"),"sources")
    return {"unique_object":True,"all_named_values":values,"source_set":source_ok,"all_named_values_and_sources":bool(values and source_ok),
            "role_map":mapping,"extra_fields":sorted(set(obj)-set(expected))}

def lock():
    dst=st.OUT/"content-sensitivity-design.json"
    if dst.exists():raise FileExistsError(dst)
    assert not list((st.HERE/"runs/replication").glob("*/*/receipt.json"))
    st.put(dst,{"utc":st.now(),"source_hash":st.filehash(Path(__file__)),"why":"One primary answer attached valid-looking citations as a map and an extra print identifier. Distinguish facts recovered from program-consumable answers.",
      "definition":"Measure the requested named non-citation fields and exact unique source filename set within a single complete block-level object, ignoring surplus fields and accepting map values for the secondary source-set count. The source-set result alone does not check the semantic assignment of role names. Keep map instances for manual inspection. Do not combine fields across objects or infer fields from unrelated prose. This supplemental count cannot change the primary grades, promotion rule or answer formatter."})

def run():
    assert st.get(st.OUT/"content-sensitivity-design.json")["source_hash"]==st.filehash(Path(__file__))
    jobs={st.key(p,c):c for _,p,c in st.items()};out={}
    for split in ("primary","replication"):
        rows=[{"job":r["job"],"arm":r["arm"],**fields(r["final"],jobs[r["job"]]["answer"])}
              for r in st.get(st.OUT/(split+"-receipts.json"))["trials"] if r["task_type"]=="evidence"]
        out[split]=rows
    out["long"]=[{"job":r["job"],"arm":r["arm"],**fields(r["final"],jobs[r["job"]]["answer"])} for r in st.get(st.OUT/"long-results.json")["trials"]]
    st.put(st.OUT/"evidence-contents.json",out)

if __name__=="__main__":
    import sys
    lock() if sys.argv[1]=="lock" else run()
