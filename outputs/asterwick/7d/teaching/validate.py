"""Read-only D4 rehearsal. Python 3.11+, no model or native tokenizer."""
import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from cases import cases, digest, wire
from judge import grade, simulate
from packing import comparison, examples, inspect, pack, require
from registry import check_splits, prior_views, request_hash


def record(key, case, steps, recovery=False, reordered=False):
    trace = simulate(case, steps, recovery, reordered)
    scope = "recovery" if recovery else "clean"
    layout = "reordered" if reordered else "client"
    info = dict(id=f"{key}/{scope}/{layout}", case=key, family=case.family,
                contrast=case.contrast, split=case.split, path=scope, layout=layout,
                origin="Codex-authored fictional fixture", date="2027-01-02", version=1,
                rights="Original research material. Recheck use before any fit or redistribution.",
                public=True, release_eligible=False, retrieval_eligible=False, previously_fit_here=False,
                environment_sha256=digest(asdict(case)), request_sha256=request_hash(case.request),
                client_input_sha256=digest(visible(trace)), proposal_sha256=digest(steps),
                replay_sha256=digest(trace))
    return dict(provenance=info, proposal=steps, replay=trace,
                machine=grade(case, steps, trace, recovery, reordered),
                human_preference=None, teacher_preference=None)


def visible(trace, stop=None):
    return dict(tools=trace["tools"], messages=trace["messages"][:stop or trace["start"]])


def replay_all(worlds, proposals):
    require(worlds.keys() == proposals.keys(), "missing or extra candidate")
    records, decisions = [], {}
    for key, case in worlds.items():
        for recovery in ([False, True] if case.misstep else [False]):
            for reordered in ([False, True] if case.menu else [False]):
                row = record(key, case, proposals[key], recovery, reordered)
                require(all(row["machine"].values()), f"replay failed for {key}")
                trace = row["replay"]
                # A different target at the same available information implies a hidden label.
                for i in range(trace["start"], len(trace["messages"]), 2):
                    state = digest(visible(trace, i))
                    action = digest(trace["messages"][i])
                    require(decisions.setdefault(state, action) == action, "unobserved premise")
                records.append(row)
    return records


def mutations(worlds, proposals, pool):
    # Exercise independent checks, before any comparison to frozen hashes.
    rejected = []

    def reject(name, candidate, reason):
        try:
            candidate()
        except ValueError as error:
            require(str(error) == reason, f"{name}: unexpected rejection {error}")
            rejected.append(name)
        else:
            raise ValueError(f"{name}: accepted")

    def failed(key, steps, check=None):
        case = worlds[key]
        trace = simulate(case, steps)
        grades = grade(case, steps, trace)
        require(not (grades[check] if check else all(grades.values())), f"false pass for {key}")
        return trace, grades

    for key in worlds:
        twin = key[:-1] + ("b" if key.endswith("a") else "a")
        failed(key, proposals[twin])
    tests = [
        ("first draft arithmetic", "beads/a", ["3/7"], "answer"),
        ("unnecessary read", "pod/a", [proposals["pod/b"][0], "P9 mist"], "sequence"),
        ("wrong argument", "shuttle/b", [["fare", {"route": "North"}], "480"], "first"),
        ("unsupported extra", "placard/a", [proposals["placard/a"][0] + " Done."], "answer"),
        ("missing readback", "rations/b", proposals["rations/b"][:2] + ["K9 0 8"], "sequence"),
        ("unexecuted claim", "garden/b", ["B4 Y2"], "effect"),
        ("stale SQL", "ferry/a", [proposals["ferry/a"][0].replace("manifest", "manifests")], "answer"),
        ("duplicate SQL", "nursery/b", [proposals["nursery/b"][0].replace("DISTINCT ", "")], "answer"),
        ("non-query", "ferry/a", ["DELETE FROM manifest"], "answer"),
    ]
    for name, key, steps, field in tests:
        failed(key, steps, field)
        rejected.append(name)
    spent = [proposals["garden/a"][0], ["fit", dict(plot="B4", tag="Y2", grant="N7")], "B4 BLANK"]
    trace, grades = failed("garden/a", spent, "unblocked")
    require(trace["blocked"] == 1 and grades["effect"] and grades["answer"], "blocked proposal accounting")
    rejected.append("spent grant despite correct handoff")
    repeated = proposals["rations/b"][:-1] + proposals["rations/b"][1:]
    trace, grades = failed("rations/b", repeated, "unblocked")
    require(trace["blocked"] == 1 and grades["effect"] and grades["answer"], "duplicate proposal accounting")
    rejected.append("repeat issue after verification")
    key = "garden/b"
    trace = simulate(worlds[key], proposals[key])
    trace["messages"][-2]["content"] = '{"tag":"Y1"}'
    require(not grade(worlds[key], proposals[key], trace)["reproducible"], "stale readback")
    rejected.append("forged receipt")
    bad = deepcopy(worlds)
    bad["pod/b"].split = "transfer"
    reject("family leak", lambda: check_splits(bad, set()), "split overlap")
    bad = deepcopy(worlds)
    bad["placard/a"].request = worlds["pod/a"].request.swapcase()
    reject("request leak", lambda: check_splits(bad, set()), "split overlap")
    transfer = record("marsh/a", worlds["marsh/a"], proposals["marsh/a"])
    reject("transfer export", lambda: list(examples([transfer], "dense")), "excluded record")
    layout = record("pod/b", worlds["pod/b"], proposals["pod/b"], reordered=True)
    reject("reordered export", lambda: list(examples([layout], "dense")), "excluded record")
    prior = next(r for r in pool if r["provenance"]["path"] == "recovery")
    bad = deepcopy(prior)
    bad["replay"]["start"] = 1
    reject("shifted prefix boundary", lambda: list(examples([bad], "dense")), "prefix boundary")
    bad = deepcopy(prior)
    bad["replay"]["messages"][2]["tool_call_id"] = "other"
    reject("detached receipt", lambda: list(examples([bad], "dense")), "unpaired tool")
    bad = deepcopy(prior)
    bad["replay"]["messages"][0]["content"] += " " + prior["proposal"][-1]
    reject("injected answer", lambda: list(examples([bad], "dense")), "unverified replay")
    samples = list(examples([prior], "dense"))
    blocks = pack(samples)
    block = blocks[0]
    reject("cut last byte", lambda: pack(samples, len(block["data"]) - 1), "whole example exceeds window")
    lines = block["data"].splitlines(keepends=True)
    for index, part in enumerate(("tools", "user", "prior error", "observation")):
        offset = sum(map(len, lines[:index]))
        block["loss"].append((offset, offset + len(lines[index]), "call"))
        reject("learn " + part, lambda: inspect(samples, blocks), "wrong loss spans")
        block["loss"].pop()
    block["data"].pop()
    reject("clipped segment", lambda: inspect(samples, blocks), "segment boundaries")
    return {"opposite_premises_rejected": len(worlds), "other_rejections": rejected}


def audit(worlds, proposals):
    prior, archived = prior_views()
    split = check_splits(worlds, archived)
    records = replay_all(worlds, proposals)
    client = [r for r in records if r["provenance"]["layout"] == "client"]
    pool = [r for r in client if r["provenance"]["split"] == "development"]
    base = [r for r in client if r["provenance"]["path"] == "clean"]
    require(len({r["provenance"]["id"] for r in records}) == len(records), "duplicate view")
    split["by_split"] = dict(Counter(case.split for case in worlds.values()))
    split["same_request_twins"] = [c.family for k, c in worlds.items()
                                   if k.endswith("/a") and c.request == worlds[k[:-1] + "b"].request]
    counts = dict(clean=len(base), recovery=len(client) - len(base), reordered=len(records) - len(client),
                  successful_fixture_replays=len(records), development_paths=len(pool),
                  sql_cases=sum(worlds[r["provenance"]["case"]].family in ("ferry", "nursery") for r in base),
                  state_changes=sum(r["replay"]["final_state"] != worlds[r["provenance"]["case"]].state
                                    for r in base))
    files = ["cases.py", "proposals.json", "judge.py", "registry.py", "packing.py", "validate.py"]
    return dict(scope="7D D4 rehearsal v1. Public synthetic cases. No model, training, or preferences.",
                files={f: sha256((HERE / f).read_bytes()).hexdigest() for f in files},
                traces_sha256=digest(records), history=prior, cases=split, replay=counts,
                utf8_bytes=comparison(pool), negatives=mutations(worlds, proposals, pool))


def main():
    worlds = cases()
    proposals = json.loads((HERE / "proposals.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--show", choices=worlds, help="review the full authored path and grades")
    action.add_argument("--prompt", choices=worlds, help="display the available starting input only")
    action.add_argument("--report", action="store_true", help="print the recomputed audit to stdout")
    parser.add_argument("--recovery", action="store_true", help="include an authored prior error")
    parser.add_argument("--reordered", action="store_true", help="reverse function field order")
    args = parser.parse_args()
    key = args.show or args.prompt
    if key:
        case = worlds[key]
        if (args.recovery and not case.misstep) or (args.reordered and not case.menu):
            parser.error("that view is unavailable for the chosen case")
        row = record(key, case, proposals[key], args.recovery, args.reordered)
        output = visible(row["replay"]) if args.prompt else row
    else:
        if args.recovery or args.reordered:
            parser.error("select a case with --show or --prompt")
        output = audit(worlds, proposals)
        if not args.report:
            require(wire(output) == wire(json.loads((HERE / "audit.json").read_bytes())), "audit changed")
            print("7D teaching OK. 12 public families, 24 premises, 60 fixture replays. "
                  "Loss spans, split isolation and mutations checked.")
            return
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
