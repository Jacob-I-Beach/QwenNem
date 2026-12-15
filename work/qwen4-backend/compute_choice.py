"""Replay a fixed thinking-mode selection rule with observed costs for both choices."""
import argparse
from pathlib import Path
from experiment import OUT,ROOT,HERE,read,write,stamp,sha

def aggregate(rows):
    metrics={}
    policies={
        "always_direct":lambda x:"direct",
        "always_high":lambda x:"high",
        "by_task":lambda x:"direct" if x["kind"]=="coding" else "high",
        "hindsight_bound":lambda x:min(["direct","high"],key=lambda m:(not x[m]["correct"],x[m]["tokens"]))
    }
    for name,choose in policies.items():
        selected=[v[choose(v)] for v in rows]
        metrics[name]={"correct":sum(x["correct"] for x in selected),"total":len(rows),
                       "output_tokens":sum(x["tokens"] for x in selected),"wall_s":round(sum(x["wall_s"] for x in selected),1)}
    return metrics

def development():
    old=read(ROOT/"outputs/Qwen4-evaluation/results.json")
    rows=[]
    for item in old["items"]:
        r={"kind":"coding" if item["suite"]=="code" else "reasoning"}
        for mode,key in (("direct","qwen_off"),("high","qwen_on")):
            v=item["scores"][key];r[mode]={"correct":v["pass"],"tokens":v["tokens"],"wall_s":v["wall_s"]}
        rows.append(r)
    return aggregate(rows)

def freeze():
    p=OUT/"thinking-rule-protocol.json"
    if p.exists():raise FileExistsError(p)
    write(p,{"frozen_utc":stamp(),"development":"The earlier 33 public tasks and their paired thinking-mode outcomes have been inspected. Development results are descriptive.",
             "rule":"Direct mode for coding repairs. High mode for reasoning and source synthesis. Use only the requested kind of work. Do not inspect the answer or the hidden grader when choosing.",
             "transfer":"Replay this rule prospectively on the pending eight direct matched tasks, independently for each checkpoint. Compare total correct deliveries and generated tokens with always-direct, always-high, and an unimplementable answer-aware least-token bound. Different task types, budgets and domain distribution can change results. No rule will be promoted on these eight alone.",
             "development_metrics":development(),"sha256":sha(Path(__file__).read_bytes())})

def finish():
    p=read(OUT/"thinking-rule-protocol.json");assert p["sha256"]==sha(Path(__file__).read_bytes())
    by={}
    for v in read(OUT/"stock-comparison-results.json")["runs"]:
        item=by.setdefault(v["weight"],{}).setdefault(v["task"],{"kind":v["kind"]})
        item[v["mode"]]={"correct":v["grade"]["pass"],"tokens":v["usage"]["completion_tokens"],"wall_s":v["wall_s"]}
    assert all(len(m)==8 for m in by.values())
    result={"development":p["development_metrics"],"transfer":{w:aggregate(list(r.values())) for w,r in by.items()}}
    write(OUT/"thinking-rule-results.json",result);return result
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--freeze",action="store_true")
    if parser.parse_args().freeze:freeze()
    else:finish()
