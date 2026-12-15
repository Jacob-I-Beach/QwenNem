"""Produce end-state, latency, intervention and paired project-level scorecards."""
import argparse
from collections import Counter, defaultdict
import itertools
import json
from pathlib import Path
from statistics import mean, median
import field as f
import trials
import teaching


def receipt_rows(name):
    return f.read(f.OUT / name)["runs"]


def panel_scores(folder):
    rows=f.read(folder/"prose-verdicts.json")["verdicts"]
    return {(r["provider"],r["arm"],r["case"]):r["accept"] for r in rows}

def tool_error(event):
    if not event["ok"]:
        return True
    files=event.get("result",{}).get("files")
    return isinstance(files,dict) and any(isinstance(v,dict) and "error" in v for v in files.values())


def breakdown(r,c,panel,short):
    g=r["grade"];kind=c["gold"]["kind"];who=(r["provider"],r["arm"],r["case"])
    sem=panel[who] if kind=="prose" else True
    literal=bool(g["pass_before_review"] and sem)
    rendered=literal
    if kind in ("brief","exact"):
        text=trials.displayed_value(r["final"])
        rendered=bool(g["scope_ok"] and g["ended"] and any(f.normalize(v)==f.normalize(text) for v in c["gold"]["answers"]))
    errors=[x["check"] for x in g["errors"]]+(["blind_prose"] if not sem else [])
    x={"case":r["case"],"project":r["project"],"skill":r["skill"],"kind":kind,"provider":r["provider"],"arm":r["arm"],
       "literal":literal,"complete":rendered,"machine_pass":g["pass_before_review"],"prose_accepted":sem if kind=="prose" else None,
       "scope":g["scope_ok"],"errors":errors,"stop":r["stop"],"model_tokens":r["model_tokens"],"input_tokens":r["input_tokens"],
       "seconds":r["wall_s"],"first_s":r["first_visible_or_tool_s"],"model_calls":r["turns"],"tools":r["tool_calls"],
       "tool_errors":sum(tool_error(e) for e in r["events"]),
       "avoidable":sum(not e["necessary"] for e in r["user_events"]),"necessary":sum(e["necessary"] for e in r["user_events"]),
       "steers":r["scripted_steers"],"short_answer":short.get(who), "details":g["details"],
       "short_correct":short[who]["correct"] if who in short else None}
    return x


def aggregate(rows):
    def total(k):return sum(r[k] for r in rows)
    skills={s:[r for r in rows if r["skill"]==s] for s in sorted({r["skill"] for r in rows})}
    timed=[r["first_s"] for r in rows if r["first_s"] is not None]
    wall=total("seconds");short=[r for r in rows if r["short_correct"] is not None]
    return {"n":len(rows),"literal":total("literal"),"complete":total("complete"),"machine":total("machine_pass"),
            "seconds":round(wall,3),"correct_per_min":round(60*total("complete")/wall,3),
            "median_job_s":round(median(r["seconds"] for r in rows),3),"median_first_s":round(median(timed),3) if timed else None,
            "avoidable":total("avoidable"),"avoidable_jobs":sum(bool(r["avoidable"]) for r in rows),"necessary":total("necessary"),
            "scripted_steers":total("steers"),"scope_failed":len(rows)-total("scope"),
            "jobs_without_avoidable":sum(r["complete"] and not r["avoidable"] for r in rows),
            "jobs_without_any_callback":sum(r["complete"] and not (r["avoidable"] or r["necessary"]) for r in rows),
            "model_calls":total("model_calls"),"tool_calls":total("tools"),"tool_errors":total("tool_errors"),
            "output_tokens":total("model_tokens"),"input_tokens":total("input_tokens"),
            "stops":dict(Counter(r["stop"] for r in rows)),
            "short_content":[sum(r["short_correct"] for r in short),len(short)],
            "by_skill":{s:{"n":len(rs),"complete":sum(r["complete"] for r in rs),"literal":sum(r["literal"] for r in rs),
                    "seconds":round(sum(r["seconds"] for r in rs),2),"short_correct":sum(r["short_correct"] is True for r in rs),
                    "out_of_short":sum(r["short_correct"] is not None for r in rs),
                    "avoidable":sum(r["avoidable"] for r in rs)} for s,rs in skills.items()}}


def contrast(a,b):
    left={r["case"]:r for r in a};right={r["case"]:r for r in b}
    assert set(left)==set(right)
    gain=[];loss=[];scope=[];required=[];by_project=Counter()
    for key,x in left.items():
        y=right[key];d=int(y["complete"])-int(x["complete"]);by_project[x["project"]]+=d
        if d>0:gain.append(key)
        if d<0:loss.append(key)
        if x["scope"] and not y["scope"]:scope.append(key)
        if ({"wait","clarify"} & set(y["errors"])) - set(x["errors"]):required.append(key)
    ds=list(by_project.values());obs=abs(sum(ds))
    permutation=mean(abs(sum(i*j for i,j in zip(ds,t)))>=obs for t in itertools.product((-1,1),repeat=len(ds)))
    return {"gained":gain,"lost":loss,"net":len(gain)-len(loss),"new_scope_failures":scope,
            "new_wait_or_clarification_failures":required,"project_net":dict(by_project),
            "two_sided_project_sign_flip_p":permutation}


def flatten(rows, jobs, votes, short):
    return [breakdown(r,jobs[r["case"]],votes,short) for r in rows]


def audit_rows(rows,jobs,grader):
    checked=Counter()
    for r in rows:
        c=jobs[r["case"]]
        root=(f.HERE/r["workspace_relative"]).resolve()
        assert root.is_relative_to(f.RUNS) and root.is_dir()
        state=f.snapshot(root)
        assert f.hash_tree(c["files"])==r["before_hashes"] and f.hash_tree(state)==r["after_hashes"],r["case"]
        reconstructed=dict(c["files"]);reconstructed.update(r["changed_contents"])
        for name in r["deleted"]: del reconstructed[name]
        assert state==reconstructed
        replay=f.grade(c,c["files"],state,r,grader)
        assert replay==r["grade"],(r["case"],replay,r["grade"])
        checked["final_workspaces"]+=1;checked["hidden_code_checks"]+=replay["details"].get("hidden_total",0)
    return checked


def short_scores(name):
    path=f.OUT/("short-content-"+name+".json")
    return {(v["provider"],v["arm"],v["case"]):v for v in f.read(path)["items"]} if path.exists() else {}


def collect(final):
    jobs={c["id"]:c for split in ("development","unseen") for c in f.jobs(split)}
    dev=receipt_rows("development-attempts.json")
    main=receipt_rows("unseen-local.json")+receipt_rows("unseen-references.json")
    votes=panel_scores(f.OUT);short=short_scores("main")
    retakes=f.read(f.OUT/"development-retries.json")["paired"]
    recovery=[]
    for t in retakes:
        u=dict(t["receipt"]);u["arm"]="retry_"+t["method"];assert t["grade"]==u["grade"]
        recovery.append(u)
    groups={"development":flatten(dev,jobs,votes,{}),"main":flatten(main,jobs,votes,short),"retakes":flatten(recovery,jobs,votes,{})}
    receipts=dev+main+recovery
    if final:
        native=receipt_rows("native-head-results.json");think=receipt_rows("thinking-results.json")
        groups.update(native=flatten(native,jobs,panel_scores(f.OUT/"native-blind"),short_scores("native")),
                      thinking=flatten(think,jobs,{},short_scores("thinking")))
        receipts+=native+think
    metrics={};paired={};individual={}
    for group,records in groups.items():
        arms=defaultdict(list)
        for r in records:arms[r["provider"]+"/"+r["arm"]].append(r)
        metrics[group]={name:aggregate(rr) for name,rr in arms.items()}
        baseline={"main":"qwen/neutral","native":"qwen/head_zero","thinking":"qwen/thinking_direct","retakes":"qwen/retry_review"}.get(group)
        if baseline:
            paired[group]={name:contrast(arms[baseline],rr) for name,rr in arms.items() if name!=baseline}
        if group=="native":
            paired[group]["learned_vs_bias"]=contrast(arms["qwen/head_bias"],arms["qwen/head_learned"])
        individual[group]=records
    preds=[]
    for r in main:
        if r["arm"]!="routed":continue
        for i,pred in enumerate(r["selected"]):
            expected=teaching.LABEL[r["skill"]] if i==0 else "deliver"
            preds.append({"case":r["case"],"phase":i,"predicted":pred,"expected":expected,"correct":pred==expected})
    cr=f.read(f.OUT/"grading-calibration.json")
    costs=[json.loads(l) for l in (f.HERE/"api-usage.jsonl").read_text().splitlines()]
    spend={p:round(sum(v["cost"] for v in costs if v["provider"]==p),7) for p in ("4o","4.1")}
    result={"metrics":metrics,"paired":paired,"cases":individual,"user_physical_interventions":0,
            "routed_guidance":{"correct":sum(r["correct"] for r in preds),"n":len(preds),"turns":preds},
            "main_blind":{"raw_answer_agreements":sum(x["agree"] for x in cr.values()),"unique_answers":sum(x["candidate_count"] for x in cr.values()),
                          "anchor_total_per_reader":sum(x["control_count"] for x in cr.values()),
                          "anchors":{j:sum(x["controls_correct"][j] for x in cr.values()) for j in ("qwen","4.1")},
                          "blind_adjudications":f.read(f.OUT/"prose-verdicts.json")["blind_adjudications"]},
            "cost":{"billable_calls_with_usage":len(costs),"by_provider_usd":spend,"estimated_usd":round(sum(spend.values()),6),"probe_upper_bound_usd":.0003,"rental_usd":0},
            "controls":trials.checks()}
    if final:
        result["archive"]=f.read(f.OUT/"archive-content.json")["rows"]
        result["native_fit"]=f.read(f.OUT/"native-training-summary.json")
        result["native_stress"]=f.read(f.OUT/"native-action-stress.json")
        shifts={}
        for label in ("head_zero","head_bias","head_learned"):
            obs=[m["action_head"] for row in native if row["arm"]==label for m in row["model_calls"] if "action_head" in m]
            comparison=[(m["natural_tool_logit"]>m["best_other_logit"],m["effective_tool_logit"]>m["best_other_logit"]) for m in obs]
            shifts[label]={"user_turn_starts":len(obs),"toward_first_tool":sum(not x and y for x,y in comparison),
                           "away_from_first_tool":sum(x and not y for x,y in comparison),
                           "median_absolute_logit_change":median(abs(m["delta"]) for m in obs)}
        result["native_first_decisions"]=shifts
        before={r["case"]:r for r in groups["main"] if r["provider"]=="qwen" and r["arm"]=="neutral"}
        after=[r for r in groups["thinking"] if r["arm"]=="thinking_direct"]
        before_raw={r["case"]:r for r in main if r["provider"]=="qwen" and r["arm"]=="neutral"}
        after_raw=[r for r in think if r["arm"]=="thinking_direct"]
        match=contrast([before[r["case"]] for r in after],after)
        result["adaptive_direct_repeat"]={"jobs":len(after),"same_completion_outcome":sum(before[r["case"]]["complete"]==r["complete"] for r in after),
                "byte_identical_visible_reply":sum(before_raw[r["case"]]["final"]==r["final"] for r in after_raw),
                "identical_final_file_hashes":sum(before_raw[r["case"]]["after_hashes"]==r["after_hashes"] for r in after_raw),
                "paired":match}
        recovery_note=f.read(f.OUT/"thinking-recovery-note.json")
        valid_high=metrics["thinking"]["qwen/thinking_high"]
        last=recovery_note["retry"]
        assert last["complete"] and recovery_note["first_attempt_equals_starter"] and recovery_note["first_attempt_hidden_passed"]<recovery_note["first_attempt_hidden_total"]
        assert f.hash_tree(f.snapshot(f.HERE/recovery_note["original_workspace_relative"]))==recovery_note["first_attempt_final_hashes"]
        low=valid_high["seconds"]-last["seconds"]+recovery_note["minimum_failed_attempt_seconds"]
        hi=valid_high["seconds"]-last["seconds"]+recovery_note["maximum_failed_attempt_seconds_including_restoration"]
        first=valid_high["complete"]-1
        result["thinking_first_attempt"]={"n":valid_high["n"],"complete":first,"literal":valid_high["literal"]-int(last["literal"]),
            "seconds_bounds":[low,hi],"correct_per_min_bounds":[60*first/hi,60*first/low],
            "with_retry_seconds_bounds":[low+last["seconds"],hi+last["seconds"]],"successful_retry":last["case"],
            "failed_workspace_audit":recovery_note}
        callback=f.read(f.OUT/"callback-results.json")["runs"];receipts+=callback
        result["callback_replay"]=[{"case":r["case"],"method":r["arm"],"machine_completion":r["grade"]["pass_before_review"],
                 "seconds":r["wall_s"],"model_calls":r["turns"],"tools":r["tool_calls"],"stop":r["stop"],
                 "avoidable":sum(not u["necessary"] for u in r["user_events"]),"necessary":sum(u["necessary"] for u in r["user_events"]),
                 "scope_ok":r["grade"]["scope_ok"],"visible_reply":r["final"]} for r in callback]
        result["workspace_replay"]=dict(audit_rows(receipts,jobs,f.Grader()))
        result["ordinary_service"]=f.read(f.OUT/"restored-thinking-pairs.json")
        f.put(f.OUT/"summary.json",result)
    else:
        f.put(f.HERE/"preliminary-summary.json",result)
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--final",action="store_true")
    record=collect(p.parse_args().final)
    for g,methods in record["metrics"].items():
        print(g,[(a,b["complete"],b["n"]) for a,b in methods.items()])
