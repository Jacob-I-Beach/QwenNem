"""Join the independent blind reading with the sealed grades after all outputs are frozen."""
from collections import defaultdict
from pathlib import Path
from study import HERE,OUT,get,put

def main():
    private=HERE/"blind-eval"
    verdicts=get(private/"review.json");mapping=get(private/"mapping.json");original=get(OUT/"transfer-results.json")["arms"]
    assert set(verdicts)==set(mapping) and len(verdicts)==24
    rows=[]
    for opaque,v in verdicts.items():
        arm,mode,k=mapping[opaque]
        frozen=next(s for s in original[arm][mode]["rows"] if s["id"]==k)
        assert k==v["case_id"] and mode==v["packet_mode"]
        content=frozen["substantive"] if v["substantive"] is None else v["substantive"]
        delivered=bool(content and v["form"] and v["file_scope"] and v["source_citations"] is not False
                       and (mode=="raw" or v.get("required_file_handoff") is not False)
                       and frozen["ended"] and frozen["elapsed_s"]<=90.01)
        if v["substantive"] is None:
            # This reviewer was asked to leave code grading to the trusted execution/format rubric.
            delivered=frozen["completed_in_time"]
        rows.append({"arm":arm,"mode":mode,"case":k,"review_substantive":content,"review_whole":delivered,
                     "frozen_whole":frozen["completed_in_time"],"reason":v["reason"],"equivalence":v["equivalence_or_grader_risk"]})
    groups={}
    for arm in ("base","candidate"):
        for mode in ("raw","agent"):
            subset=[r for r in rows if r["arm"]==arm and r["mode"]==mode]
            groups[arm+"_"+mode]={"n":len(subset),"substantive":sum(bool(s["review_substantive"]) for s in subset),
                                 "whole":sum(s["review_whole"] for s in subset),"frozen_whole":sum(s["frozen_whole"] for s in subset)}
    put(OUT/"blind-review.json",{"scope":"One independent Codex review with anonymous response IDs; supplied code correctness comes from the WASI executions. No human votes are claimed.",
                                  "groups":groups,"rows":rows})
    print(groups)

if __name__=="__main__":main()
