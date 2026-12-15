"""Analyze tool work, repeated actions and observable failure surfaces."""
from collections import Counter,defaultdict
import json
import re
import statistics as stats
import time
import analyse
import study as st
import transfer_learning

def compact_query(args):
    v=args.get("sql",args.get("expression",args.get("path",""))) if isinstance(args,dict) else ""
    return re.sub(r"\s+"," ",str(v).strip().lower().rstrip(";"))

def run():
    out={};clarifications=[]
    jobs={st.key(p,c):c for _,p,c in st.items()}
    for split in ("primary","replication"):
        rr,_=analyse.audited_rows(split)
        detailed={}
        for arm in sorted({r["arm"] for r in rr}):
            rs=[r for r in rr if r["arm"]==arm]
            pre=Counter();dup=0;tool_errors=0;grounded=0;queried=0;plan_times=[]
            kinds=Counter();visible_omissions=0;transparent_failures=0
            for r in rs:
                c=jobs[r["job"]];grade=r["request_grade"]
                es=r["events"]
                prep=[e for e in es if e["stage"]=="precheck"]
                plan_times.extend(c["wall_s"] for c in r["calls"] if c["stage"]=="plan")
                for e in prep:
                    pre[(e["name"] if e["ok"] else e["name"]+"/error")]+=1
                    if e["ok"] and e["name"] in ("calculate","read_file","query_tables"):
                        dup+=any(s["stage"]=="work" and s["name"]==e["name"] and compact_query(s["args"])==compact_query(e["args"]) for s in es)
                for e in es:
                    tool_errors+=not e["ok"];kinds[e["name"]]+=1
                    if e["name"]=="query_tables" and e["ok"]:
                        queried+=1;grounded+=bool(re.search(r"\bfrom\b",compact_query(e["args"])))
                if not grade["pass"]:
                    visible_omissions+=grade["evidence_visible"]<grade["required_evidence"]
                    transparent_failures+=grade["required_evidence"]>0 and grade["evidence_visible"]==grade["required_evidence"]
                if c.get("clarification"):
                    for e in r["user_events"]:
                        if not e["necessary"]:
                            clarifications.append({"split":split,"job":r["job"],"arm":arm,"question":e["question"][:500],
                                "asked_correctly_elsewhere":bool(grade["necessary_questions"]),"terms":c["clarification"]["terms"]})
            detailed[arm]={"tool_events":dict(kinds),"tool_errors":tool_errors,"prechecks":dict(pre),"identical_check_reissued":dup,
                           "median_precheck_model_s":stats.median(plan_times) if plan_times else None,
                           "successful_sql":queried,"successful_sql_with_from":grounded,"failed_with_all_annotated_spans_visible":transparent_failures,
                           "failed_with_unobserved_excerpt_or_sql_only":visible_omissions}
        out[split]=detailed
    labels=st.get(st.OUT/"primary-diagnosis.json")["train_rows"]
    timing=[]
    for _ in range(21):
        t=time.perf_counter();model=transfer_learning.fit(labels);timing.append(time.perf_counter()-t)
    same=max(abs(a-b) for xs,ys in zip(model["coefficients"],st.get(st.OUT/"route-coefficients.json")["coefficients"]) for a,b in zip(xs,ys))
    st.put(st.OUT/"mechanism-observations.json",{"split":out,"rejected_questions_in_choice_jobs":clarifications,
          "fit_reproduction":{"repeats":len(timing),"median_cpu_s":stats.median(timing),"largest_coefficient_difference":same,
          "feature_count":len(model["means"]),"output_coefficients_including_intercepts":len(model["routes"])*(len(model["means"])+1)},
          "limits":"Visible excerpt matches indicate access, not comprehension. An SQL result can provide the answer without repeating an annotated source line. A syntactically successful query or calculation can use the wrong filters or operands."})

if __name__=="__main__":run()
