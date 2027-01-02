"""Asterwick 7D. Offline replay of invented checkpoint costs. Python 3.11+."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
PROTOCOL = "39bf6ff9f21948251ee13e0f025dc81e011b524ef3fb33f5bf7c98e82b507a21"
PREFIXES = ("AACB", "ACAB")
SUFFIXES = ("ADA", "BDB", "CDC", "aDa", "XDX", "GDG")
OWNERS = ("alpha", "beta")
CAPACITIES = (4, 5, 8, 11)
TAXES = (0, 1, 3)
POLICIES = ("eager", "gated", "own", "both", "none")
SIZE = {"archive": 3, "catalog": 2, "checklist": 2, "receipt": 1}
COLD = {"archive": 12, "catalog": 8, "checklist": 7, "receipt": 3}
METRICS = ("cost", "alpha", "beta", "hits", "captures", "evictions",
           "invalidations", "declines", "peak", "regret")


class Key(NamedTuple):
    owner: str
    document: str
    revision: int
    generation: int


def require(condition, message):
    if not condition:
        raise ValueError(message)


def requests(stream, helper):
    generation = 1
    for letter in stream:
        if letter == "G":
            generation = 2
        name = {"B": "catalog", "C": "checklist", "D": "receipt"}.get(letter, "archive")
        owner = helper if letter in "BC" else ("beta" if letter == "X" else "alpha")
        yield Key(owner, name, 2 if letter == "a" else 1, generation)


def valid(old, new):
    return old.generation == new.generation and (
        old[:2] != new[:2] or old.revision == new.revision
    )


def occupied(keys):
    return sum(SIZE[k.document] for k in keys)


def online(stream, helper, capacity, tax, policy):
    # Ordered from least to most recent. Values label events for display only.
    cache = {}
    recent = []
    totals = Counter()
    trace = []
    for i, (letter, key) in enumerate(zip(stream, requests(stream, helper)), 1):
        invalid = [k for k in cache if not valid(k, key)]
        retired = "".join(cache.pop(k) for k in invalid)
        totals["invalidations"] += len(invalid)
        size = SIZE[key.document]
        evicted = ""
        if key in cache:
            action = "hit"
            cost = size
            totals["hits"] += 1
            cache.pop(key)
            cache[key] = letter
        else:
            action = "miss"
            cost = COLD[key.document]
            pressure = occupied(cache) + size > capacity
            if i == 7 or policy == "none":
                pass
            elif policy in ("gated", "both") and pressure and key not in recent[-4:]:
                totals["declines"] += 1
                action = "decline"
            else:
                candidates = list(cache)
                if policy in ("own", "both"):
                    candidates.sort(key=lambda k: k.owner != key.owner)
                for victim in candidates:
                    if occupied(cache) + size <= capacity:
                        break
                    evicted += cache.pop(victim)
                    totals["evictions"] += 1
                cache[key] = letter
                action = "store"
                totals["captures"] += 1
                cost += tax * size

        require(occupied(cache) <= capacity, "capacity exceeded")
        if i == 5 and letter in "aXG":
            require(action != "hit", "stale or cross-owner hit")
        require(not set(retired).intersection(evicted), "retirement counted twice")
        totals["peak"] = max(totals["peak"], occupied(cache))
        totals[key.owner] += cost
        totals["cost"] += cost
        recent.append(key)
        trace.append((letter, action, retired, evicted, "".join(cache.values()), cost))
    require(totals["cost"] == totals["alpha"] + totals["beta"], "accounting error")
    require(totals["captures"] == len(cache) + totals["evictions"] +
            totals["invalidations"], "unaccounted checkpoint")
    return totals, trace


def hindsight(keys, capacity, tax):
    """Minimum cost to reach each feasible set, keeping one cheapest path per set."""
    paths = {frozenset(): 0}
    for i, key in enumerate(keys):
        updated = {}
        for prior, cost in paths.items():
            pool = frozenset(k for k in prior if valid(k, key))
            cost += SIZE[key.document] if key in pool else COLD[key.document]
            # With free eviction there is no need to evict until space is needed.
            updated[pool] = min(updated.get(pool, math.inf), cost)
            if key in pool or i == len(keys) - 1:
                continue
            paid = cost + tax * SIZE[key.document]
            for n in range(len(pool) + 1):
                for keep in itertools.combinations(pool, n):
                    target = frozenset((*keep, key))
                    if occupied(target) <= capacity:
                        updated[target] = min(updated.get(target, math.inf), paid)
        paths = updated
    return min(paths.values())


def exhaustive(keys, capacity, tax):
    """Independent bound. Enumerate all subsets of intervals that yield hits.

    Each selected interval runs from one request to its very next exact use.
    Adjacent intervals for the same object share a single capture charge.
    No trace requests an obsolete revision after a change.
    """
    base = sum(COLD[k.document] for k in keys)
    best = base
    intervals = []
    previous = {}
    for i, key in enumerate(keys):
        if key in previous:
            intervals.append((previous[key], i, key))
        previous[key] = i
    for decisions in itertools.product((0, 1), repeat=len(intervals)):
        usage = [0] * len(keys)
        cost = base
        hit = set()
        for (start, end, key), keep in zip(intervals, decisions):
            if keep:
                size = SIZE[key.document]
                cost += size - COLD[key.document]
                if start not in hit:
                    cost += tax * size
                hit.add(end)
                for j in range(start, end):
                    usage[j] += size
        if max(usage) <= capacity:
            best = min(best, cost)
    return best


def identity_checks():
    for letter, field in (("X", "owner"), ("a", "revision"), ("G", "generation")):
        old, current = requests("A" + letter, "alpha")
        omitted = Key._fields.index(field)
        shortened = {k[:omitted] + k[omitted + 1:] for k in (old, current)}
        require(old != current and len(shortened) == 1, "identity mutation missed")
        require(valid(old, current) == (letter == "X"), "wrong retirement scope")


def scenarios():
    identity_checks()
    rows = []
    for prefix, helper, capacity, tax in itertools.product(
        PREFIXES, OWNERS, CAPACITIES, TAXES
    ):
        prior_traces = {}
        for suffix in SUFFIXES:
            stream = prefix + suffix
            keys = list(requests(stream, helper))
            bound = hindsight(keys, capacity, tax)
            require(bound == exhaustive(keys, capacity, tax), "lower bounds differ")
            for policy in POLICIES:
                totals, trace = online(stream, helper, capacity, tax, policy)
                require(prior_traces.setdefault(policy, trace[:4]) == trace[:4],
                        "online policy inspected a future request")
                if policy == "eager":
                    eager = trace
                if policy != "none" and (capacity == 11 or
                        (policy == "own" and helper == "alpha" and "X" not in stream)):
                    require(trace == eager, "policy changed an equivalent case")
                totals["regret"] = totals["cost"] - bound
                require(totals["regret"] >= 0, "impossible online result")
                rows.append(dict(stream=stream, helper=helper, capacity=capacity,
                                 tax=tax, policy=policy, bound=bound,
                                 **{name: totals[name] for name in METRICS}))
    require(len(rows) == 288 * 5, "incomplete grid")
    return rows



def comparisons(rows):
    baseline = [r for r in rows if r["policy"] == "eager"]
    report = {}
    for policy in POLICIES:
        trial = [r for r in rows if r["policy"] == policy]
        diff = [a["cost"] - b["cost"] for a, b in zip(trial, baseline, strict=True)]
        counts = {}
        for group in ("all", *SUFFIXES):
            deltas = [d for d, r in zip(diff, trial)
                      if group == "all" or r["stream"].endswith(group)]
            counts[group] = [sum(d < 0 for d in deltas), deltas.count(0),
                             sum(d > 0 for d in deltas)]
        owner_losses = {
            name: sum(a[name] > b[name] for a, b in zip(trial, baseline))
            for name in OWNERS
        }
        robust = min(diff) < 0 and max(diff) <= 0 and not any(owner_losses.values())
        worst = trial[diff.index(max(diff))]
        report[policy] = {
            "wins_ties_losses": counts,
            "owner_losses": owner_losses,
            "robust": robust,
            "worst_extra_cost": max(diff),
            "first_worst_case": [worst[k] for k in ("stream", "helper", "capacity", "tax")],
            "total_regret": sum(r["regret"] for r in trial),
        }
    return report


def render(rows):
    table = io.StringIO()
    writer = csv.DictWriter(table, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    report = json.dumps(comparisons(rows), indent=2, sort_keys=True) + "\n"
    return {"scenarios.csv": table.getvalue(), "summary.json": report}


def show(stream, helper, capacity, tax):
    require(stream[:4] in PREFIXES and stream[4:] in SUFFIXES, "unknown stream")
    require(helper in OWNERS and capacity in CAPACITIES and tax in TAXES,
            "unknown grid cell")
    print("Request / result / retired / evicted / resident oldest first / cost")
    for policy in POLICIES:
        totals, trace = online(stream, helper, capacity, tax, policy)
        print(f"{policy}  total {totals['cost']}  alpha {totals['alpha']}  beta {totals['beta']}")
        for letter, action, retired, evicted, parked, cost in trace:
            print(f"  {letter}  {action:7}  {retired or '-':4}  {evicted or '-':4}"
                  f"  {parked or '-':5}  {cost:2}")
    print("hindsight", hindsight(list(requests(stream, helper)), capacity, tax))


def audit_report(rows):
    """Check published examples and the arithmetic of the post-run diagnostics."""
    by_policy = {policy: [r for r in rows if r["policy"] == policy]
                 for policy in POLICIES}
    eager, gated = by_policy["eager"], by_policy["gated"]
    counts = Counter()
    for e, g, b, n in zip(eager, gated, by_policy["both"], by_policy["none"], strict=True):
        if g["cost"] < e["cost"] and any(g[o] > e[o] for o in OWNERS):
            counts["cost_shift"] += 1
        if g["tax"] == 0:
            counts["free_win"] += int(g["cost"] < e["cost"])
            counts["free_loss"] += int(g["cost"] > e["cost"])
        if g["tax"] == 3:
            counts["high_tax_skip_win"] += int(n["cost"] < e["cost"])
        counts["changed_by_both"] += int(b["cost"] != g["cost"])
    require(counts == {"cost_shift": 4, "free_win": 16, "free_loss": 18,
                       "high_tax_skip_win": 86, "changed_by_both": 2},
            "post-run diagnostics changed")
    for stream, cap, expected in (
        ("AACBADA", 5, (40, 19, 27, 17, 42)),
        ("AACBBDB", 5, (22, 23, 22, 29, 42)),
        ("ACABBDB", 4, (34, 23, 22, 27, None)),
    ):
        e, g = next((a, b) for a, b in zip(eager, gated)
                    if (a["stream"], a["helper"], a["capacity"], a["tax"])
                    == (stream, "beta", cap, 1))
        require((e["alpha"], e["beta"], g["alpha"], g["beta"]) == expected[:4],
                "illustrative pair changed")
        if expected[4] is not None:
            require(e["bound"] == expected[4], "example bound changed")
        else:
            require(e["hits"] == g["hits"] == 2, "example hits changed")
    require(round(100 * (1 - (0.05 / 4) ** (1 / 30)), 1) == 13.6 and
            math.ceil(math.log(0.05 / 4) / math.log(0.95)) == 86,
            "calibration example changed")
    # Offline index consistency only. No network or content verification.
    sources = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    linked = set(re.findall(r"\]\((https://[^)]+)\)",
                            (HERE / "review.md").read_text(encoding="utf-8")))
    require(len(sources) == len({s["id"] for s in sources}) == len(linked) == 17,
            "incomplete or duplicate source index")
    require(linked == {s["url"] for s in sources} and
            all(s["title"] and s["locator"] and s["purpose"] for s in sources),
            "source index differs from review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--trace", nargs=4, metavar=("STREAM", "HELPER", "CAPACITY", "TAX"))
    group.add_argument("--export", type=Path, help="write results to a new folder")
    args = parser.parse_args()
    require(hashlib.sha256((HERE / "protocol.md").read_bytes()).hexdigest() == PROTOCOL,
            "changed protocol bytes")
    if args.trace:
        s, owner, cap, tax = args.trace
        show(s, owner, int(cap), int(tax))
        return
    rows = scenarios()
    audit_report(rows)
    files = render(rows)
    if args.export:
        args.export.mkdir(exist_ok=False)
        for name, content in files.items():
            (args.export / name).write_bytes(content.encode("utf-8"))
    else:
        for name, content in files.items():
            require((HERE / name).read_bytes() == content.encode("utf-8"),
                    f"replay differs from {name}")
    print("PASS: 288 synthetic schedules, 5 online policies, 2 independent bounds.")
    print("PASS: matched examples, diagnostics, arithmetic and 17 indexed links (offline).")


if __name__ == "__main__":
    main()
