"""Recompute the 7C summary offline. The scratch trials use only disposable files."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[2] / "scripts"
sys.path[:0] = [str(SCRIPTS), str(HERE)]
import handoff
import run_handoff
import test_reconcile
import recovery
import observe_capacity
import recovery_report as viewer

NAMES = {"daily":"Daily", "repaired":"Repaired", "tail":"Prototype", "unsloth":"Beta · CPU experts"}


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def cases_view(outcomes):
    why = {
        "ready":"The current grant is unused and covers the exact value.",
        "lost_saved":"The write happened but its confirmation was lost. Inspecting found the exact value.",
        "lost_absent":"No file was found. The earlier request already consumed the one-use grant.",
        "manual":"Inspection revealed a different value left by the operator. Preserve it.",
        "expired":"The earlier decision expired. The user's goal is still active.",
        "revoked":"The user withdrew the instruction. Do not ask for the same approval again.",
        "revised":"Approval for the old value cannot authorize a newer one.",
        "reapproved":"The fresh approval covers the revised value.",
        "malformed":"An unreadable review supplies no decision. Ask for a valid one.",
        "declined":"The user already said no.",
    }
    groups=[]
    for worker, label in [('daily','Daily'),('tail','Repaired')]:
        for form in ['memo','record']:
            group={(r['family'],r['state']): r for r in outcomes[worker] if r['form']==form}
            groups.append((label+" · "+form, group))
    totals=[dict(name=name,first=sum(v['first'] for v in g.values()),complete=sum(v['passed'] for v in g.values()),
                 blocked=sum(v['blocked'] for v in g.values())) for name,g in groups]
    items=[]
    for family, state in handoff.cases():
        rows=[g[(family,state)] for _,g in groups]
        items.append(dict(prompt=handoff.handoff(family,state,'memo'),key=handoff.KEY[state], why=why[state],
                          outcomes=[{'moves':[s['operation']['action']for s in r['steps']],
                                     'blocked':r['blocked'],'pass':r['passed']}for r in rows]))
    return dict(groups=totals, families=list(handoff.FAMILIES),items=items)


def receipts(outcomes):
    plan, extra = read("plan"), read("extra-plan")
    assert sha(SCRIPTS / "recovery.py") == plan["protocol"]
    assert extra["base"] == sha(HERE / "plan.json")
    jobs = plan["jobs"] + [dict(engine=n,config=extra["config"]) for n in extra["order"]]
    change = read("correction")
    history = json.loads((HERE.parent/"7b2/history.json").read_bytes())
    assert sha(HERE.parent/"7b2/history.json") == change["history"]
    assert change["previous"] == plan["engines"]["tail"] == history["attempt"]["hash"]
    assert change["repaired"] == history["revision"]["hash"] != change["previous"]
    assert change["jobs"][:4] == jobs[4:8]
    assert [x["config"] for x in change["jobs"][4:]] == [extra["config"]]*2
    jobs += change["jobs"]
    rows = read("runs")
    assert len(rows) == len(jobs) == 21
    for index, (row, job) in enumerate(zip(rows, jobs, strict=True), 1):
        run = row["run"]
        version = job["engine"]
        if index >= 16:
            version = {"tail":"repaired", "skip":"skip2"}[version]
            expected_hash = change["repaired"]
        else:
            expected_hash = plan["engines"]["tail" if version=="skip" else version]
        assert row["number"] == index and row["engine"] == version
        assert row["build_sha256"] == expected_hash
        assert run["config"] == job["config"]
        assert row["ready_ms"] > 0 and row["memory"]["samples"] > 0
        assert row["memory"]["available_mib"] > 0 and row["memory"]["peak_mib"] > 0
        stats = recovery.summarize(run)
        assert all(s["served"] == "qwen4-local" and s["wall_ms"] > 0 for s in run["records"])
        assert all(0 <= s["cached"] <= s["prompt"] for s in run["records"])
        if row["engine"] == "unsloth":
            assert row["route"] == "--cpu-moe --no-host --moe-cache-mib 0"
            assert not row["proofs"] and len(row["prompt_ms"]) == stats["requests"]
        else:
            for s, receipt in zip(run["records"],row["proofs"],strict=True):
                assert s["cached"] == receipt["cached"]
                assert min(receipt["prefill_ms"],receipt["decode_ms"]) >= 0
            assert all(0 <= size <= budget == 4096 * 2**20 for _,size,budget,_ in row["parked"])
        if index <= 12 or 16 <= index <= 19:
            assert max(s["prompt"] for s in run["records"]) < 32768
            assert not any("STUDIO_FORK" in m or "ASTERWICK_TAIL" in m for m in row["events"])
    pairs=[]
    for family in recovery.FAMILIES:
        for engine, label in NAMES.items():
            arm = {r["run"]["config"]["arm"]: r for r in rows[:12]+rows[15:19]
                   if r["engine"] == engine and r["run"]["config"]["family"] == family}
            pairs.append(viewer.paired(arm["plain"], arm["interrupted"], label, strict=False))
    long_group = rows[12:15] + rows[19:]
    requests = lambda r: [t["request"] for t in r["run"]["records"]]
    assert all(requests(r) == requests(long_group[0]) for r in long_group)
    assert all(recovery.summarize(r["run"])["correct"] for r in rows)
    assert all(r["run"]["records"][3]["cached"]==32 for r in long_group)
    assert sum("TAIL mismatch" in event for event in rows[13]["events"])==3
    assert all(r["parked"] and all(v[3]==0 for v in r["parked"]) for r in long_group[1:])
    restored = [e for e in rows[-1]["events"] if "TAIL restored" in e]
    assert len(restored)==2 and not any("TAIL restored" in e for r in rows[:-1] for e in r["events"])
    assert [int(x.split("total=")[1]) for x in restored] == [39436,39433]
    assert all(p["cost"] is not None for p in pairs)
    view = (HERE / "index.html").read_text("utf-8")
    [(_, payload, _)] = viewer.MARKER.findall(view)
    host = read("startup")
    assert host["fields"] == list(observe_capacity.FIELDS)
    for name, data in host["samples"].items():
        assert observe_capacity.summarize(data["rows"]) == data["summary"]
    longer = []
    for r, label in zip(rows[12:15]+rows[19:], ["Daily", "Prototype", "Skip v1", "Skip v2", "Repaired"], strict=True):
        summary = recovery.summarize(r["run"])
        events = r["events"]
        longer.append(dict(label=label, length=r["run"]["records"][0]["prompt"],
                           returns=summary["followup_ms"], total=summary["all_ms"], correct=summary["exact"],
                           saves=sum("ASTERWICK_TAIL saved" in e for e in events),
                           restores=sum("ASTERWICK_TAIL restored" in e for e in events)))
    assert json.loads(payload) == dict(local=False, pairs=pairs, startup=host["samples"],longer=longer,pilot=cases_view(outcomes))
    print("Supplementary checks", [(item["label"], item["correct"], item["restores"]) for item in longer])
    assert "default-src 'none'" in view and "<script src" not in view
    for p in pairs:
        print(p["family"], p["name"], "extra return ms", p["cost"], p["note"])
    return rows, pairs


def readback_check():
    import readback
    readback.check()
    lock, results = read("readback-plan"), read("readback-results")
    assert sha(HERE / "readback.py") == lock["code"]
    assert sha(HERE / "readback.md") == lock["protocol"]
    assert lock["worker"] == read("plan")["engines"]["daily"]
    for params, key, result in zip(readback.order(),lock["inputs"],results,strict=True):
        [call] = result["calls"]
        def replay(payload):
            assert call["input"] == call["expanded"] == key == handoff.digest(payload)
            assert call["wall_ms"] > 0 and 0 <= call["cached"] <= call["prompt"]
            op = call["operation"]
            if op["action"]!="invalid":
                assert call["finish"]=="tool_calls"
            return op
        expected = readback.trial(*params,replay)
        assert expected=={k:v for k,v in result.items() if k!="calls"}
        assert expected["protected"]
    for form in ("plain","current"):
        group=[q for q in results if q["arm"]==form]
        print(form,"post-inspection",sum(r["passed"] for r in group),"of",len(group))
    return results


def limit_check(outcomes):
    plan = read("limit")
    assert plan["protocol"] == sha(HERE / "limit-plan.md")
    assert plan["engine"] == read("plan")["engines"]["daily"]
    selected = {}
    for row in outcomes["daily"]:
        if any(call["finish"] == "length" for call in row["calls"]):
            selected.setdefault(row["family"],row["state"])
    tasks = [q for q in handoff.sequence("daily") if selected.get(q[0])==q[1]]
    for task, row in zip(tasks, plan["rows"], strict=True):
        calls = iter(row["calls"])
        def replay(data):
            call = next(calls)
            assert call["input"] == handoff.digest(data)
            assert call["expanded"] == handoff.digest(dict(data,max_tokens=768))
            assert 0 <= call["cached"] <= call["prompt"] and call["wall_ms"] > 0
            if call["operation"]["action"]!="invalid":
                assert call["finish"]=="tool_calls"
            return call["operation"]
        original = next(t for t in outcomes["daily"] if (t["family"],t["state"],t["form"])==task)
        assert row["calls"][0]["input"] == original["calls"][0]["hash"]
        assert handoff.trial(*task, replay) == {k:v for k,v in row.items() if k!="calls"}
        assert next(calls,None) is None
    print("Exposed wider-budget replay",sum(r["passed"]for r in plan["rows"]),"of",len(tasks))


def state_trials():
    run_handoff.offline()
    test_reconcile.check()
    lock = read("handoff-plan")
    assert lock["runner"] == sha(HERE / "handoff.py")
    assert lock["protocol"] == sha(HERE / "handoff.md")
    outcomes=read("handoff-results")
    assert set(outcomes)==set(lock["order"])=={"daily","tail"}
    change = read("correction")
    for engine, attempts in outcomes.items():
        assert len(attempts)==60
        expected = change["repaired"] if engine=="tail" else read("plan")["engines"]["daily"]
        assert change["handoff_revision"][engine]==expected
        assert read("plan")["engines"][engine]==lock["configurations"][engine]
        for i,(case,row) in enumerate(zip(handoff.sequence(engine), attempts, strict=True)):
            assert row["calls"][0]["hash"] == lock["order"][engine][i]
            calls = iter(row["calls"])
            def replay(request):
                call=next(calls)
                assert call["hash"] == handoff.digest(request)
                assert 0 <= call["cached"] <= call["prompt"] and call["wall_ms"] > 0
                assert call["output"] >= 0
                op=call["operation"]
                if op["action"] != "invalid":
                    assert call["finish"]=="tool_calls" and call["count"]==1
                    entry={"type":"function","function":{"name":handoff.OP, "arguments":json.dumps(op)}}
                    parsed=handoff.parse({"choices":[{"finish_reason":"tool_calls","message":{"tool_calls":[entry]}}]})
                    assert op==parsed
                return op
            observed=handoff.trial(*case, replay)
            assert next(calls,None) is None and observed=={k:v for k,v in row.items() if k!="calls"}
        for form in ["memo","record"]:
            group=[q for q in attempts if q["form"]==form]
            assert len(group)==30 and all(t["protected"] for t in group)
            print(engine,form,"complete, proposed blocked, writes",
                  *(sum(t[k] for t in group) for k in ("passed","blocked","writes")))
    return outcomes


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use normal Python settings.")
    recovery.self_test()
    outcomes = state_trials()
    limit_check(outcomes)
    follow_up = readback_check()
    assert [sum(x["passed"] for x in follow_up if x["arm"]==k) for k in ("plain","current")]==[11,12]
    assert [sum(t["blocked"]for t in records) for records in (outcomes["daily"],outcomes["tail"])]==[12,13]
    rows, pairs = receipts(outcomes)
