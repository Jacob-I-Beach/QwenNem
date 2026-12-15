"""Offline audit for the published native-session receipts and final score table."""
from pathlib import Path
import hashlib
import json
import sys

def verify(root):
    def get(path):return json.loads((root/path).read_text(encoding="utf-8"))
    plan=get(Path("locked-plan.json")); result=get(Path("results.json"))
    assert len(plan["order"])==len(result["rows"])==48
    frozen=dict(plan["inputs"])
    for receipt in sorted((root/"amendments").glob("*/receipt.json")):
        for name,change in json.loads(receipt.read_text(encoding="utf-8"))["files"].items():
            assert name in ("worker.py","study_design.py")
            assert frozen[name]==change["original"]==hashlib.sha256((receipt.parent/name).read_bytes()).hexdigest()
            frozen[name]=change["amended"]
    for name,h in frozen.items():
        actual=root/name if name.startswith("exam/") or name=="protocol.md" else root/"methods"/name
        assert hashlib.sha256(actual.read_bytes()).hexdigest()==h,name
    results={r["trial"]:r for r in result["rows"]}
    samples=[json.loads(line) for line in (root/"environment/clean-game-samples.jsonl").read_text().splitlines() if line.strip()]
    actual_prompts=get(Path("native-prompt-audit.json"))
    cells=set()
    for item in plan["order"]:
        r=get(Path("receipts")/(item["trial"]+".json"))
        row=results[item["trial"]]
        assert r["case"]==item["case"]==row["case"] and r["arm"]==item["arm"]==row["arm"]
        assert (r["case"],r["arm"]) not in cells
        cells.add((r["case"],r["arm"]))
        assert r["native_api_session"] and r["admitted"] and r["receipt_session"]==r["sid"]+".jsonl"
        assert r["game_absent_at_boundaries"] and actual_prompts[r["trial"]]["native_session"]==r["sid"]
        obs=[s for s in samples if r["start"]-3<=s["at"]<=r["frozen_at"]]
        assert obs and not any(z["game_running"] for z in obs)
        clock=[r["start"],*[s["at"] for s in obs if s["at"]>=r["start"]],r["frozen_at"]]
        assert max(right-left for left,right in zip(clock,clock[1:]))<=8
        assert r["limit_s"]==90 and 0<=r["elapsed_s"]<=90.01
        assert r["changed"]==sorted(p for p in r["cutoff_files"].keys()|r["initial_files"].keys()
                                     if r["cutoff_files"].get(p)!=r["initial_files"].get(p))
        high,on=r["arm"].startswith("H"),r["arm"].endswith("1")
        reqs=[w for w in r["wire"] if w["event"]=="request"];assert reqs
        ordinary=0
        for i,w in enumerate(reqs):
            assert w["enabled"]==high and w["budget"]==(768 if high else 0) and w["max_tokens"]==2048
            assert w["model"]=="qwen4-local"
            if ordinary and w["tool_names"]==["respond_in_schema"]:continue
            assert {"read_file","write_file"}<=set(w["tool_names"])
            ordinary+=1
            assert any("verifier" in name.lower() and "check" in name.lower() for name in w["tool_names"])==on
        assert ordinary
        assert on or not r["checks"]
        assert row["completed"]==bool(row["substantive"] and row["delivery"] and row["scope_ok"] and row["timely"])
        assert row["timely"]==r["end_turn_in_time"]
        if r["end_turn_in_time"]:assert 0<=r["end_wall"]-r["start"]<=90
    for arm,stat in result["stats"].items():
        rows=[v for v in results.values() if v["arm"]==arm];assert len(rows)==12
        assert stat["complete"]==sum(x["completed"] for x in rows)
        assert abs(stat["elapsed_s"]-sum(x["elapsed_s"] for x in rows))<.02
        assert stat["allocated_s"]==1080
        assert stat["by_domain"]=={d:sum(x["completed"] for x in rows if x["domain"]==d) for d in ("math","code","research")}
    for path,h in get(Path("file-sha256.json")).items():
        assert hashlib.sha256((root/path).read_bytes()).hexdigest()==h,path
    print("Verified all 48 native receipts, treatment flags, file changes, completion rules, score totals and evidence hashes.")

if __name__=="__main__":
    verify(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent)
