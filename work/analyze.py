"""Verify the paired runs and print the held-out results. Uses the Python standard library."""

import argparse
import json
from pathlib import Path
from statistics import mean, median


SEEDS = (101, 211, 307, 401, 503)
VARIANTS = ("standard", "one", "two")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def summarize(root):
    configs = {v: read(root / f"confirm_{v}" / "config.json") for v in VARIANTS}
    assert len({c["eval_sha256"] for c in configs.values()}) == 1
    for config in configs.values():
        settings = config["settings"]
        assert settings["seeds"] == list(SEEDS) and settings["split"] == "test" and settings["eval_size"] == 1188
    rows = []
    for seed in SEEDS:
        runs = {v: read(root / f"confirm_{v}" / f"{seed}-shuffle.json") for v in VARIANTS}
        assert len({r["corpus_sha256"] for r in runs.values()}) == 1
        for run in runs.values():
            assert (run["seed"], run["arm"], run["parameters"], run["training_tokens"], run["steps"]) == (seed, "shuffle", 102400, 1966080, 4096)
            assert [h["step"] for h in run["history"]] == [0, 4096]
        rows.append({"seed": seed, **{v: runs[v]["history"][-1] for v in VARIANTS}})
    means = {v: {k: mean(row[v][k] for row in rows) for k in ("agree_acc", "conflict_acc", "prediction_flip", "both_correct", "follows_false_hint")} for v in VARIANTS}
    comparisons = {}
    for control in ("standard", "two"):
        diffs = [row["one"]["conflict_acc"] - row[control]["conflict_acc"] for row in rows]
        comparisons[control] = {"paired_differences": diffs, "median": median(diffs), "positive_seeds": sum(d > 0 for d in diffs)}
    passed = all(c["median"] >= .10 and c["positive_seeds"] >= 4 for c in comparisons.values()) and means["one"]["agree_acc"] >= means["standard"]["agree_acc"] - .02
    return {"per_seed": rows, "means": means, "comparisons": comparisons, "passed_predeclared_rule": passed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()
    summary = summarize(args.root)
    print("Wrong-sign accuracy    Standard    One back    Two back")
    for row in summary["per_seed"]:
        print(f"Seed {row['seed']:3d}             " + "  ".join(f"{row[v]['conflict_acc']:9.2%}" for v in VARIANTS))
    print("Mean                 " + "  ".join(f"{summary['means'][v]['conflict_acc']:9.2%}" for v in VARIANTS))
    print("Passed the decision rule:", summary["passed_predeclared_rule"])
