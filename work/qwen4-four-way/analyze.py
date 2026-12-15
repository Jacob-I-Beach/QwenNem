"""Join prospective receipts with execution tests and blinded judgments."""
from collections import Counter
from itertools import combinations
import statistics
from common import ARMS,HERE,LAB,LIMIT,catalog,get,put
from grade_jobs import code_grades,scope_ok
from study_design import validate,verify_run

def reviewer_grades():
    grades={}; disagreements=[];decisions=HERE/"grading/reconciled.json"
    rulings=get(decisions) if decisions.exists() else {}
    for wave in range(1,5):
        folder=HERE/"grading"
        mapping=get(folder/f"mapping-{wave}.json")
        panels=[]
        for who in ("a","b"):
            data=get(folder/f"reviewer-{who}-{wave}.json")
            if isinstance(data,dict):data=data.get("grades",data.get("rows",[]))
            by_id={r["response_id"]:r for r in data}
            if set(by_id)!=set(mapping):raise ValueError(f"Incomplete blinded review {who} {wave}")
            panels.append(by_id)
        for opaque,trial in mapping.items():
            a,b=(p[opaque] for p in panels)
            fields=("substantive","delivery","linked_note")
            if any(a.get(k)!=b.get(k) for k in fields):
                disagreements.append({"response_id":opaque,"case_id":a["case_id"],"first":a,"second":b})
                if opaque not in rulings:continue
                chosen=rulings[opaque]
            else:chosen=a
            grades[trial]={"substantive":bool(chosen["substantive"]),"delivery":bool(chosen["delivery"]),
                           "linked_note":chosen.get("linked_note"),"reason":chosen["reason"]}
    put(HERE/"grading/disagreements.json",disagreements)
    if any(d["response_id"] not in rulings for d in disagreements):raise RuntimeError("Blinded conflicts need adjudication")
    return grades

def summary():
    plan=validate();cases=catalog()
    code_path=HERE/"grading/code-grades.json"
    required={r["trial"] for r in plan["order"] if cases[r["case"]]["domain"]=="code"}
    if not code_path.is_file() or set(get(code_path))!=required:code_grades()
    grades={**get(code_path),**reviewer_grades()}
    rows=[]
    for x in plan["order"]:
        r=get(HERE/"runs"/(x["trial"]+".json"));verify_run(r,x);g=grades[x["trial"]];case=cases[r["case"]]
        scope=scope_ok(case,r,g)
        requests=[z for z in r["wire"] if z["event"]=="request"]
        outs=[z for z in r["wire"] if z["event"]=="end"]
        public=case.get("target") or g.get("linked_note")
        firstid=requests[0]["call_id"]
        first=next((z for z in outs if z["call_id"]==firstid),{})
        usage=first.get("usage") or {}
        pending={p.get("requestId",str(i)):p for i,p in enumerate(r["pending"]) if isinstance(p,dict)}
        rows.append({"trial":r["trial"],"period":x["period"],"case":r["case"],"domain":case["domain"],"arm":r["arm"],
          "completed":bool(r["end_turn_in_time"] and scope and g["substantive"] and g["delivery"]),"substantive":g["substantive"],"delivery":g["delivery"],
          "scope_ok":scope,"timely":r["end_turn_in_time"],"elapsed_s":r["elapsed_s"], "stop":r["terminal"].get("stopReason","unrecorded"),
          "correct_file_at_cutoff":bool(public and g["substantive"] and g["delivery"] and scope and public in r["cutoff_files"]),
          "requested_file":bool(public),"tools":len(r["actions"]),"model_calls":len(requests),"checks":len(r["checks"]),
          "check_modes":[z["mode"] for z in r["checks"]],"checker_errors":sum(isinstance(z.get("result"),dict) and "error" in z["result"] for z in r["checks"]),
          "reasoning_chars":sum(z["reasoning_characters"] for z in outs),"token_receipt_calls":sum(bool(z["usage"]) for z in outs),
          "recorded_output_tokens":sum(z["usage"].get("completion_tokens",0) for z in outs),
          "first_input":usage.get("prompt_tokens"),"first_cached":usage.get("prompt_tokens_details",{}).get("cached_tokens"),
          "timing_snapshot_delta_s":round(max(0,r["frozen_at"]-(r["start"]+LIMIT)),3),
          "files_changed":r["changed"],"public_cases_passed":g.get("public"),"hidden_cases_passed":g.get("hidden"),
          "pending_requests":len(pending),"pending_kinds":[p.get("kind") for p in pending.values()],
          "ask_user_actions":sum(e["name"]=="ask_user_question" for e in r["actions"]),
          "grading_reason":g.get("reason","Executable public and hidden cases")})
    stats={}
    for a in ARMS:
        group=[r for r in rows if r["arm"]==a];n=len(group);assert n==12
        success=sum(r["completed"] for r in group);used=sum(r["elapsed_s"] for r in group)
        cache=[r["first_cached"] for r in group if r["first_cached"] is not None]
        stats[a]={"attempted":n,"complete":success,"by_domain":{d:sum(r["completed"] for r in group if r["domain"]==d) for d in ("math","code","research")},
                  "substantive":sum(r["substantive"] for r in group),"on_time":sum(r["timely"] for r in group),
                  "elapsed_s":round(used,2),"allocated_s":n*LIMIT,"jobs_per_actual_minute":round(success*60/used,3),
                  "checked_jobs":sum(r["checks"]>0 for r in group),"checker_calls":sum(r["checks"] for r in group),
                  "checker_errors":sum(r["checker_errors"] for r in group),
                  "reasoning_characters":sum(r["reasoning_chars"] for r in group),
                  "first_cached_median":statistics.median(cache) if cache else None,"first_cache_measurements":len(cache),
                  "unintended_changes":sum(not r["scope_ok"] for r in group),
                  "jobs_waiting_for_user":sum(bool(r["pending_requests"]) for r in group),
                  "coding_patches_passing_all_public_and_hidden_at_snapshot":sum(r["domain"]=="code" and r["public_cases_passed"]==4 and r["hidden_cases_passed"]==12 for r in group),
                  "timely_complete_if_incidental_test_files_are_accepted":sum(r["substantive"] and r["delivery"] and r["timely"] and (r["scope_ok"] or r["domain"]=="code" and all(p in ("solution.py","_check.py","test_solution.py") for p in r["files_changed"])) for r in group),
                  "good_files_without_timely_handoff":sum(r["correct_file_at_cutoff"] and not r["timely"] for r in group)}
    pairs={}
    ix={(r["case"],r["arm"]):r for r in rows}
    for a,b in (("D0","H0"),("D1","H1"),("D0","D1"),("H0","H1"),("D0","H1")):
        wins=[c for c in cases if ix[c,b]["completed"] and not ix[c,a]["completed"]]
        losses=[c for c in cases if ix[c,a]["completed"] and not ix[c,b]["completed"]]
        pairs[a+"->"+b]={"gained":wins,"lost":losses,"tied":len(cases)-len(wins)-len(losses)}
    any_pass=[c for c in cases if any(ix[c,a]["completed"] for a in ARMS)]
    all_pass=[c for c in cases if all(ix[c,a]["completed"] for a in ARMS)]
    uncached={c:{a:ix[c,a]["first_input"]-ix[c,a]["first_cached"] for a in ARMS
                 if ix[c,a]["first_input"] is not None and ix[c,a]["first_cached"] is not None} for c in cases}
    judge_sensitivity={}
    for who in ("a","b"):
        totals={a:sum(r["completed"] for r in rows if r["domain"]=="code" and r["arm"]==a) for a in ARMS}
        for wave in range(1,5):
            mapping=get(HERE/"grading"/f"mapping-{wave}.json")
            batch=get(HERE/"grading"/f"reviewer-{who}-{wave}.json")
            if isinstance(batch,dict):batch=batch.get("grades",batch.get("rows",[]))
            for v in batch:
                original=get(HERE/"runs"/(mapping[v["response_id"]]+".json"))
                if v["substantive"] and v["delivery"] and original["end_turn_in_time"] and scope_ok(cases[original["case"]],original,v):
                    totals[original["arm"]]+=1
        judge_sensitivity[who]=totals
    res={"stats":stats,"pairs":pairs,"rows":rows,"blind_disagreements":len(get(HERE/"grading/disagreements.json")),
         "initial_uncached_tokens":uncached,"complete_by_unreconciled_reviewer":judge_sensitivity,
         "per_project_observed":{"all_settings_completed":all_pass,"at_least_one_completed":any_pass,
                                 "none_completed":[c for c in cases if c not in any_pass]}}
    put(HERE/"analysis.json",res)
    return res

if __name__=="__main__":
    print(summary()["stats"])
