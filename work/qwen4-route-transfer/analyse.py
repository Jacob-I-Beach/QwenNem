"""Compute project-paired scores and verify receipts against saved files."""
import argparse
from collections import Counter,defaultdict
from pathlib import Path
import json
import random
import statistics as stats
import study as st
import assistant_runtime as ag
import request_grade
import scoring

def med(v):return stats.median(v) if v else None
def pct(v,p):return sorted(v)[round((len(v)-1)*p)]
def samples(split):
    values=[]
    for p in (st.HERE/"telemetry").glob(split+"-*.jsonl"):
        values += [json.loads(l) for l in p.read_text(encoding="utf8").splitlines() if l]
    return sorted(values)

def summary(rows):
    n=len(rows);s=sum(r["wall_s"] for r in rows);g=[r["request_grade"] for r in rows]
    calls=[c for r in rows for c in r["calls"]]
    wh=[r["gpu_wh"] for r in rows if r.get("gpu_wh") is not None]
    return {"n":n,"completed":sum(x["pass"] for x in g),"original_completed":sum(r["grade"]["pass"] for r in rows),
            "wall_s":s,"jobs_per_min":60*sum(x["pass"] for x in g)/s,"median_job_s":med([r["wall_s"] for r in rows]),
            "median_first_work_s":med([r["first_useful_event_s"] for r in rows if r["first_useful_event_s"] is not None]),
            "tokens":sum(r["tokens"] for r in rows),"input_tokens":sum(x["usage"].get("prompt_tokens",0) for x in calls),
            "avoidable":sum(x["avoidable_questions"] for x in g),"necessary":sum(x["necessary_questions"] for x in g),
            "scope_violations":sum(not x["scope_ok"] for x in g),"bad_write_jobs":sum(bool(x["unrequested_writes"] or x["premature_write"]) for x in g),
            "final_readbacks":sum(x["final_readback"] is True for x in g),"delivery_jobs":sum(x["final_readback"] is not None for x in g),
            "mean_router_s":sum(r["router_s"] for r in rows)/n,"router_s":sum(r["router_s"] for r in rows),
            "gpu_board_Wh":sum(wh) if wh else None,"power_covered_jobs":len(wh),
            "routes":dict(Counter(r["route"] for r in rows)),"failures":dict(Counter(x["failure"] for x in g if not x["pass"])),
            "by_job_family":{t:[sum(r["request_grade"]["pass"] for r in rows if r["task_type"]==t),sum(r["task_type"]==t for r in rows)] for t in sorted({r["task_type"] for r in rows})}}

def preference(metrics,arms):
    return min(arms,key=lambda a:(-metrics[a]["completed"],metrics[a]["avoidable"],metrics[a]["wall_s"],a))

def compare(rows,a,b):
    x={r["job"]:r for r in rows if r["arm"]==a};y={r["job"]:r for r in rows if r["arm"]==b};assert set(x)==set(y)
    projects=defaultdict(list);wins=[];losses=[];new_wrong_writes=[]
    for k in sorted(x):
        xx=x[k]["request_grade"];yy=y[k]["request_grade"]
        delta=int(xx["pass"])-int(yy["pass"]);projects[x[k]["project"]].append(delta)
        if delta>0:wins.append(k)
        if delta<0:losses.append(k)
        if (xx["unrequested_writes"] or xx["premature_write"]) and not (yy["unrequested_writes"] or yy["premature_write"]):new_wrong_writes.append(k)
    randomizer=random.Random(8713);p=list(projects);draws=[]
    for _ in range(3000):
        vals=[d for project in randomizer.choices(p,k=len(p)) for d in projects[project]]
        draws.append(sum(vals)/len(vals))
    sa=summary(list(x.values()));sb=summary(list(y.values()))
    n=len(x);gain=sa["completed"]-sb["completed"];ratio=sa["wall_s"]/sb["wall_s"]
    bar=(gain>=(3 if n==32 else 2) and ratio<=1.10) or (gain>=0 and ratio<=.80)
    return {"candidate":a,"baseline":b,"delta_completed":gain,"wins":wins,"losses":losses,"wall_ratio":ratio,
            "avoidable_difference":sa["avoidable"]-sb["avoidable"],"new_wrong_writes":new_wrong_writes,
            "project_bootstrap_delta_rate_95":[pct(draws,.025),pct(draws,.975)],"meets_practical_bar":bool(bar and sa["avoidable"]<=sb["avoidable"] and not new_wrong_writes)}

def audited_rows(split):
    timestamp_samples=samples(split)
    rows=st.get(st.OUT/(split+"-receipts.json"))["trials"]
    cases={st.key(p,c):(p,c) for _,p,c in st.items()};am=st.get(st.OUT/"grade-clarification.json")
    assert am["source_hash"]==st.filehash(st.HERE/"request_grade.py")
    changed=[]
    for r in rows:
        p,c=cases[r["job"]]
        r["request_grade"]=request_grade.corrected(r,c)
        if r["request_grade"]["pass"]!=r["grade"]["pass"]:changed.append([r["job"],r["arm"]])
        root=st.receipt_path(split,p,c,r["arm"]).parent/"project"
        actual={q.relative_to(root).as_posix():q.read_bytes().decode() for q in root.rglob("*") if q.is_file()}
        assert {n:ag.digest(s) for n,s in actual.items()}==r["final_hashes"]
        assert {n:s for n,s in actual.items() if p["files"].get(n)!=s}==r["changed"]
        assert {n:ag.digest(s) for n,s in p["files"].items()}==r["initial_hashes"]
        packet,shown=ag.assemble(c["question"],p["files"],r["route"])
        assert ag.digest(packet)==r["packet_sha256"] and ag.digest(shown)==r["shown_sha256"]
        assert scoring.grade(dict(r,shown=shown),c,r["user_events"])==r["grade"]
        contact=[x for x in timestamp_samples if r["start_epoch"]<=x[0]<=r["start_epoch"]+r["wall_s"]]
        r["gpu_wh"]=stats.mean(x[1] for x in contact)*r["wall_s"]/3600 if contact else None
    return rows,changed

def write(split):
    rows,changed=audited_rows(split);arms=sorted({r["arm"] for r in rows})
    metrics={a:summary([r for r in rows if r["arm"]==a]) for a in arms}
    fixed=preference(metrics,st.rp.ROUTES);selector=preference(metrics,("cheap","model"))
    pc=st.get(st.OUT/"primary-scorecard.json") if split=="replication" else None
    control=pc["fixed_winner"] if pc else fixed
    paired={a:compare(rows,a,control) for a in arms if a!=control}
    if pc:
        paired["taught_against_same_learned_policy"]=compare(rows,"taught","learned")
        paired["learned_against_primary_selector"]=compare(rows,"learned",pc["selector_winner"])
    grouped=defaultdict(dict)
    for r in rows:grouped[r["job"]][r["arm"]]=r
    oracle=[];disagreement={}
    for k,g in grouped.items():
        oracle.append(min((g[a] for a in st.rp.ROUTES),key=lambda r:(not r["request_grade"]["pass"],r["request_grade"]["avoidable_questions"],r["wall_s"])))
    for a in [v for v in arms if v not in st.rp.ROUTES and v!="taught"]:
        d=[(g[a],g[g[a]["route"]]) for g in grouped.values() if g[a]["route"] in st.rp.ROUTES]
        disagreement[a]={"same_route_replay_outcome_changes":sum(x["request_grade"]["pass"]!=y["request_grade"]["pass"] for x,y in d),
                          "pairs":len(d),"router_fallbacks":sum(x["router_text"] is not None and len(__import__("re").findall(r"\b(direct|think|focus|check)\b",x["router_text"].lower()))!=1 for x,_ in d)}
    summary_doc={"split":split,"fixture_jobs":len(grouped),"projects":len({r["project"] for r in rows}),"trials":len(rows),
                 "metrics":metrics,"fixed_winner":fixed,"selector_winner":selector,"frozen_comparator":control,"paired":paired,
                 "oracle_diagnostic":summary(oracle),"selection_repeats":disagreement,"grade_changes":changed,"audited_workspaces":len(rows),
                 "power":"One-second nvidia-smi GPU-board samples within the recorded job interval, estimated with mean power times duration. CPU, DRAM and the rest of the computer are excluded.",
                 "utc":st.now()}
    st.put(st.OUT/(split+"-scorecard.json"),summary_doc)
    print(split,[(a,v["completed"],round(v["wall_s"])) for a,v in metrics.items()],flush=True)
    return summary_doc

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("split",choices=("primary","replication"));write(p.parse_args().split)
