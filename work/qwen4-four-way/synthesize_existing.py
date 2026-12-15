"""Reconcile published clean grades and acknowledged edits. No model or compiler calls."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from common import HERE, ROOT, get, put

OUT = ROOT / "outputs" / "Qwen4-four-way"


def finish_breakdown(rows):
    completed = [r for r in rows if r["completed"]]
    assert all(r["substantive"] for r in completed)
    return {
        "attempts": len(rows),
        "completed": len(completed),
        "substantive_but_incomplete": sum(r["substantive"] and not r["completed"] for r in rows),
        "substantive_failure": sum(not r["substantive"] for r in rows),
    }


def last_solution_edit(row):
    run = get(HERE / "runs" / (row["trial"] + ".json"))
    transcript = next((HERE / "lab/qwen-runtime/projects").glob("*/chats/" + run["sid"] + ".jsonl"))
    workspace = (HERE / "lab/clean-desktop-work").resolve()
    target = workspace / "solution.py"
    code = run["initial_files"][target.name]
    pending = {}
    times = []
    for line in transcript.read_text(encoding="utf-8-sig").splitlines():
        e = json.loads(line)
        for part in e.get("message", {}).get("parts", []):
            call = part.get("functionCall")
            if call and call["name"] in ("edit", "write_file"):
                args = call["args"]
                path = (workspace / args["file_path"]).resolve()
                if path == target:
                    pending[call["id"]] = (call["name"], args)
            reply = part.get("functionResponse")
            if not reply or reply["id"] not in pending:
                continue
            name, args = pending.pop(reply["id"])
            output = str(reply["response"].get("output", ""))
            if not (output.startswith("Successfully") or
                    (output.startswith("The file:") and "has been updated" in output[:350])):
                raise ValueError(f"Unrecognized target edit result in {row['trial']}")
            if name == "write_file":
                code = args["content"]
            else:
                assert args["old_string"] in code
                code = code.replace(args["old_string"], args["new_string"], -1 if args.get("replace_all") else 1)
            times.append(datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp())
    assert times and not pending and code == run["cutoff_files"][target.name]
    end = min(run["start"] + run["limit_s"], run["frozen_at"], run["end_wall"])
    assert run["start"] <= times[-1] <= end
    return {
        "trial": row["trial"], "project": row["case"], "arm": row["arm"],
        "public_passed": row["public_cases_passed"], "hidden_passed": row["hidden_cases_passed"],
        "full_job": row["completed"], "stop_reason": row["stop"],
        "last_acknowledged_solution_edit_epoch": times[-1], "effective_end_epoch": end,
        "seconds_after_last_solution_edit": round(end - times[-1], 3),
        "reconstructed_final_file_sha256": sha256(code.encode()).hexdigest(),
    }


def main():
    results = get(OUT / "results.json")
    rows = results["rows"]
    assert len(rows) == 48 and len({r["case"] for r in rows}) == 12
    failed = Counter(r["case"] for r in rows if not r["substantive"])
    coding = [last_solution_edit(r) for r in rows if r["domain"] == "code"]
    passing = [x for x in coding if (x["public_passed"], x["hidden_passed"]) == (4, 12)]
    groups = {}
    for value, label in [(True, "completed"), (False, "incomplete")]:
        seconds = [x["seconds_after_last_solution_edit"] for x in passing if x["full_job"] == value]
        groups[label] = {"n": len(seconds), "median_seconds": round(median(seconds), 3),
                         "min_seconds": min(seconds), "max_seconds": max(seconds)}
    out = {
        "scope": "Retrospective reanalysis of one clean 48-attempt study, with four conditions on the same 12 projects.",
        "interpretation": "The post-edit interval includes legitimate checking and reporting. Hidden-test success was known only to the grader. Attainable speedups require a separate live intervention.",
        "all": finish_breakdown(rows),
        "arms": {arm: finish_breakdown([r for r in rows if r["arm"] == arm]) for arm in results["stats"]},
        "substantive_failures_by_project": dict(failed.most_common()),
        "passing_patch_post_edit_intervals": groups,
        "coding": coding,
        "published_result_sha256": sha256((OUT / "results.json").read_bytes()).hexdigest(),
    }
    put(OUT / "failure-breakdown.json", out)
    print(json.dumps({"all": out["all"], "post_edit": groups, "matched_files": len(coding)}))


if __name__ == "__main__":
    main()
