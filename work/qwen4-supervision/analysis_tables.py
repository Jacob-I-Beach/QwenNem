from collections import defaultdict
import json
from pathlib import Path
import statistics as st
from curriculum import HERE,OUT,rows
from controls import next_tasks
from equivalence import functional,permitted_batch_prefix

ARMS=("unchanged","final","decision")
def read(p):return json.loads(Path(p).read_text(encoding="utf8"))
def repeated_reads(trace):
    successful=set();pending={};repeats=0
    for e in trace:
        if e["event"]=="call":
            a=e.get("args",{});p=str(a.get("file_path") or a.get("path") or "").replace("\\","/").lower()
            name=e["name"].split("__")[-1]
            if name in ("edit","write_file","replace"):successful={k for k in successful if k[0]!=p}
            if name=="read_file":pending[e["id"]]=(p,a.get("offset",0),a.get("limit"))
        elif e["event"]=="tool" and e.get("id") in pending:
            key=pending.pop(e["id"]);v=e.get("result") or {}
            if isinstance(v,dict) and "output" in v:
                repeats+=int(key in successful);successful.add(key)
    return repeats
def likelihood(arm):
    samples={r["id"]:r for r in rows(HERE/"nll"/arm/"items.jsonl")}
    mapping=read(HERE/"data/map.json");corpus=rows(HERE/"data/decision.jsonl")
    def summary(items):
        groups=defaultdict(list)
        for family,item in items:groups[family].append(samples[item])
        all_items=[x for v in groups.values() for x in v]
        return {"families":len(groups),"items":len(all_items),
                "family_macro_nll":st.mean(st.mean(x["mean_nll"] for x in v) for v in groups.values()),
                "correct_tokens":sum(x["top_correct"] for x in all_items),"positions":sum(x["scored"] for x in all_items)}
    result={k:summary([(r["family"],mapping[k][r["id"]]) for r in corpus if r["split"]=="validation"]) for k in ("decision","final")}
    public=rows(HERE.parent/"qwen4-weight-transfer/public-replay/replay.jsonl")
    result["public"]=summary([(r["family"],"old-control-"+r["id"]) for r in public if r["split"]=="validation"])
    return result
def baseline_ranking(native_rows,scores):
    keyed={(r["arm"],r["id"]):r for r in scores}
    next_cases={r["id"]:r for r in next_tasks()}
    results={}
    for arm in ARMS:
        tests=[x for x in scores if x["arm"]==arm];assert len(tests)==8
        traces=[x for x in native_rows if x["arm"]==arm]
        first_tokens=[next((call["usage"]["prompt_tokens"] for call in r["model_calls"] if "prompt_tokens" in call["usage"]),None) for r in traces]
        controls=HERE/"control-runs"/arm
        hard=[read(p) for p in controls.glob("hard-*.json")];nxt=[read(p) for p in controls.glob("next-*.json")]
        assert len(hard)==4 and len(nxt)==8
        long=read(controls/"long.json");assert long["usage"]["prompt_tokens"]==131072
        sec=sum(r["seconds"] for r in tests)
        inc=[r["id"] for r in tests if r["complete"] and not keyed["unchanged",r["id"]]["complete"]]
        lost=[r["id"] for r in tests if not r["complete"] and keyed["unchanged",r["id"]]["complete"]]
        d={"completed":sum(x["complete"] for x in tests),"substantive":sum(x["substantive"] for x in tests),
           "with_evidence":sum(x["evidence"] for x in tests),"scope_failures":sum(not x["scope"] for x in tests),
           "write_scope_failures":sum(bool(x["unauthorized_changed"]) for x in tests),
           "timed_out":sum(x["timeout"] for x in tests),"extra_questions":sum(x["avoidable_questions"] for x in tests),
           "needed_requests":sum(x["needed_questions"] for x in tests),"seconds":round(sec,3),
           "complete_per_minute":round(sum(x["complete"] for x in tests)*60/sec,3),"gained_vs_base":inc,"lost_vs_base":lost,
           "next_new":sum(x["strict"] for x in nxt if not x["id"].startswith("ember-")),
           "next_training_rehearsals":sum(x["strict"] for x in nxt if x["id"].startswith("ember-")),
           "hard_correct":sum(x["substantive"] for x in hard),"hard_bare_json":sum(x["strict"] for x in hard),
           "long_codes":long["codes"],"long_order":long["ordered"],"long_seconds":long["seconds"],
           "native_validation":likelihood(arm)}
        d["median_project_seconds"]=round(st.median(x["seconds"] for x in tests),3)
        d["functional_next_new"]=sum(functional(next_cases[x["id"]],x) for x in nxt if not x["id"].startswith("ember-"))
        d["also_valid_first_edit_of_requested_batch"]=sum(permitted_batch_prefix(next_cases[x["id"]],x) for x in nxt if not x["id"].startswith("ember-"))
        d["functional_next_training_rehearsals"]=sum(functional(next_cases[x["id"]],x) for x in nxt if x["id"].startswith("ember-"))
        d["families_with_both_variants_complete"]=sum(all(x["complete"] for x in tests if x["family"]==f) for f in {x["family"] for x in tests})
        available=[v for v in first_tokens if v is not None]
        d["median_initial_prompt_tokens"]=st.median(available) if available else None
        d["project_tool_calls"]=sum(len(r["actions"]) for r in traces)
        d["same_file_read_repeats_without_intervening_write"]=sum(repeated_reads(r["trace"]) for r in traces)
        results[arm]=d
    return results
