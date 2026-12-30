"""Recalculate the published Phase 3 checks without a model, GPU or network."""
import hashlib
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def inclusion(rows, field, expected):
    left, right = (sum(r[k][field] for r in rows) for k in ("old", "new"))
    gained = sum(r["new"][field] and not r["old"][field] for r in rows)
    lost = sum(r["old"][field] and not r["new"][field] for r in rows)
    require((left, right, gained, lost) == expected, (field, left, right, gained, lost))


def rank():
    rows = read("ranking")
    require(len(rows) == len({r["id"] for r in rows}) == 35, "ranking cohort")
    for key, expected in [("reader", {"lexical": (2, 6, 15), "sentence": (6, 15, 19),
                                      "rules": (7, 16, 18), "joint": (5, 17, 20)}),
                          ("transfer", {"lexical": (3, 11, 12), "sentence": (5, 12, 13),
                                        "joint": (5, 12, 14)})]:
        subset = [r for r in rows if r["set"] == key]
        require(len({r["source"] for r in subset}) == 1, "corpus digest")
        for method, targets in expected.items():
            data = [r["methods"][method] for r in subset]
            got = (sum(r["rank"] == 1 for r in data), sum((r["rank"] or 999) <= 3 for r in data),
                   sum(r["present"] for r in data))
            require(got == targets, (method, key, got))
    data = read("reading")
    for size, expected in [("short", [(27, 35, 8, 0), (26, 35, 9, 0), (26, 35, 9, 0)]),
                           ("long", [(25, 32, 7, 0), (22, 32, 10, 0), (22, 31, 9, 0)])]:
        part = [r for r in data if r["size"] == size]
        require(len(part) == 35 and {r["id"] for r in part} == {r["id"] for r in rows}, "reader pairing")
        require(all(0 < r[k]["returned"] <= r["blocks"] for r in part for k in ("old", "new")),
                "charge returned text")
        for field, scores in zip(("present", "two", "mixed"), expected):
            inclusion(part, field, scores)
    require(len({r["digest"] for r in data}) == len(data) == 70, "page pairing")


def policy():
    p = read("policy")
    for arm, totals in {"baseline": (28, 75), "candidate": (20, 53),
                        "narrow": (28, 75), "final": (28, 75)}.items():
        rows = p[arm]
        require(len(rows) == 40 and (sum(r["calls"] for r in rows),
                sum(r["indexes"] for r in rows)) == totals, "provider scope")
        require(sum(r["pages"] for r in rows) == 7, "page requests")
        require(sum(r["status"] == "found" for r in rows if r["case"] == "changed_target") == 3,
                "new qualifier")
        first = next(r for r in rows if r["case"] == "opposed")
        require(("repeated observation" in first["label"]) == (arm == "baseline"), "comparison")
    prior, candidate = p["wire-prior"], p["wire-fixture"]
    require([r["id"] for r in candidate if r["status"] == "strategy_exhausted"] == [4, 5, 6],
            "generic repeats")
    require(not any(r["target"] for r in prior) and sum(r["target"] for r in candidate) == 1,
            "controlled rehearsal")
    require(all(r["status"] == "no_results" for r in candidate if r["id"] in (7, 8, 9, 10, 25, 26)),
            "preserve changed scope")


def recovery():
    data = {r["tag"]: r for r in read("recovery")}
    require(len(data) == 6, "worker count")
    for key, job in data.items():
        calls = job["calls"]
        negative = key in ("changed", "outsider")
        require(len(calls) == (3 if negative else 5), key)
        trace = "\n".join(job["trace"])
        used = [r["reused"] for r in calls[2::2]]
        require(all(0 <= c["reused"] <= c["input"] for c in calls), "positions")
        if key == "bigger":
            require(job["cap"] == 128 and all(c["finish"] == "length" and not c["correct"] for c in calls),
                    "omitted failed pilot")
        else:
            require(job["cap"] == 1536 and all(c["correct"] and c["output"] == c["expected"] and
                    c["finish"] == "stop" for c in calls), key)
        if key in ("active", "archive", "bigger"):
            expected = [c["input"] for c in calls[:-1:2]]
            require(used == expected == [int(v) for v in re.findall(r"STUDIO_LANE return=(\d+)", trace)],
                    "actual return")
            require(min(used) > 24576 and max(used) <= 49152, "extended range")
        else:
            require(not any(used), "stale reuse")
            require({"changed": "miss=Changed", "outsider": "miss=Owner", "previous": "Err(Size)"}[key]
                    in trace, "mismatch type")
        copies = re.findall(r"bytes=(\d+) capacity=(\d+) headroom=Some\(\((\d+), (\d+)\)\) admitted=true", trace)
        require(len(copies) == (0 if key == "previous" else len(used)), "capture count")
        for event in copies:
            cost, cap, ram, commit = map(int, event)
            require(cost <= cap <= 960 * 2**20 and min(ram, commit) >= cost + 2**31, "admission")
            require(("copy=Ok(" + str(cost) + ")") in trace, "actual payload")
            if key == "archive":
                require(cost > 640 * 2**20, "old byte ceiling")
    a, b = [data[key]["calls"] for key in ("previous", "active")]
    for k in ("step", "input", "digest", "output", "generated"):
        require([x[k] for x in a] == [x[k] for x in b], k)
    require([sum(c["milliseconds"] for c in arm) for arm in (a, b)] == [381538, 164130], "clock")
    require([sum(c["milliseconds"] for c in arm[1:]) for arm in (a, b)] == [254760, 38396], "interrupted")
    require(hashlib.sha256((HERE / "fixtures.py").read_bytes()).hexdigest() == read("build")["release"]["fixtures"],
            "protocol drift")


def studio():
    live = read("live")
    jobs = {row["name"]: row for row in live}
    prompts = read("studio-prompts")
    require(len(live) == len(jobs) == 14, "complete attempt inventory")
    for job in live:
        require(job["unchanged"] and job["prompt"] == prompts[job["task"]], "scope mismatch")
        require(job["total_ms"] > 0 and job["requests"], "actual hardware record")
        require(all(0 <= r["cached"] <= r["prompt"] for r in job["requests"]), "cache accounting")
    for a,b in [("control","finalfocus"),("gap","finalgap"),("official","secondweb"),("inkling","secondink")]:
        require(jobs[a]["prompt"] == jobs[b]["prompt"], "paired wording")
    for k,expected in [("control",3),("verified",3),("finalfocus",1)]:
        reads = jobs[k]["trace"]
        require(len(reads) == expected and "amber key" in reads[-1]["targets"]
                and 90 in reads[-1]["passage_ids"], k)
        require(all("amber key" not in t["targets"] for t in reads[:-1]), "first useful block")
    require(jobs["official"]["stops"] == 1 and jobs["finalfocus"]["trace"][0]["joint"], "tool support")
    require(len(jobs["gap"]["trace"]) == 10 and len(jobs["finalgap"]["trace"]) == 3, "empty turn")
    require([t["status"] for t in jobs["finalgap"]["trace"]] == ["no_results"]*3, "no results")
    require(jobs["echo"]["censored"] and jobs["inkling"]["censored"], "failed attempts")
    require(len(jobs["inkling"]["restores"]) == 8 and len(jobs["echo"]["trace"]) == 13, "intervention")
    for job in live:
        for r in job["restores"]:
            require(any(r == u["cached"] for u in job["requests"]), "return has no matching usage")
    pairs = read("paired-reads")
    require(len(pairs) == 17 and [sum(pair[key]["hit"] for pair in pairs)
            for key in ("prior","earlier","fixture")] == [5,9,11], "cross-replay")
    require(read("recall") == {"old": [True, True, True], "new": [False, False, True]}, "turn isolation")
    html = (HERE / "index.html").read_text(encoding="utf-8")
    packed = html.split('<script type="application/json" id="records">',1)[1].split("</script>",1)[0]
    require(json.loads(packed) == {k:read(k) for k in ("live","reading","recovery")}, "offline dashboard")


if __name__ == "__main__":
    rank()
    policy()
    recovery()
    studio()
    print("Runtime 03 checks passed. Graded text and intervention labels are recorded review judgments.")
