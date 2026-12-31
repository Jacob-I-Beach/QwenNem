"""CPU-only test oracle. Payloads are byte counts. No engine, CLI, GPU or model."""
import json
import sys
from dataclasses import dataclass, replace
from pathlib import Path


CAP = 4 << 30
evidence = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))["lend-fork"]
mark, = evidence["marks"]
fork, size = mark["rows"], mark["bytes"]
first, second = evidence["declined"]
checks = []


def check(name, passed):
    if not passed:
        raise AssertionError(name)
    checks.append(name)


check("recorded fork", (fork, size) == (127008, 1749678080))
check("recorded declines", [first, second] ==
      [[fork, size, 672681472], [fork, size, 617251840]])
cached = {r["case"]: r["cached"] for r in evidence["requests"]}
check("recorded reuse", cached == {"before": 0, "interrupt": 0, "after": fork,
      "unasked": fork, "revised": 0, "repeat-change": 32})

# Hypothesis only. Use the prefill.rs unit-test boundaries and fit the first
# refusal to [system, history, fork]. Hold out the second refusal.
system, keep = 32, 131192
stride, remainder = divmod(3 * size - (CAP - first[2]), 2 * fork - keep - system)
fixed = size - stride * fork
check("integral positive fit", remainder == 0 and min(stride, fixed) > 0)
old = b"s" * system + b"a" * (keep - system)
edit = old[:100] + b"b" + old[101:]


@dataclass(frozen=True)
class Entry:
    name: str
    kind: str
    prefix: bytes
    owner: int = 0
    chat: str = "one"
    document: str = "A"
    revision: int = 1
    shape: str = "text"
    pinned: bool = False

    def cost(self):
        return fixed + stride * len(self.prefix)

    def scope(self):
        return self.owner, self.chat, self.document, self.shape


def used(pool):
    return sum(entry.cost() for entry in pool)


def reuse(pool, prompt, owner=0, shape="text"):
    return max((len(e.prefix) for e in pool if e.owner == owner and
                e.shape == shape and prompt.startswith(e.prefix)), default=0)


def release(pool, receipt, successor):
    # A trusted, independently committed release names an exact old entry.
    # No request, byte count, age, sys bit or text resemblance creates a receipt.
    matches = [e for e in pool if (e.scope(), e.revision, e.name, e.kind) == receipt]
    if len(matches) != 1:
        return pool
    entry = matches[0]
    if (entry.kind not in ("fork", "history") or entry.pinned
            or not entry.chat or not entry.document or entry.scope() != successor.scope()
            or entry.revision >= successor.revision):
        return pool
    return tuple(e for e in pool if e is not entry)


def stage(pool, incoming, fault="", busy=0):
    base = used(pool) + busy
    want = incoming.cost()
    if fault == "abort-before" or want > min(CAP // 2, CAP - base):
        return pool, base
    if fault == "allocation":
        return pool, base + want // 2
    if fault == "abort-after-copy":
        return pool, base + want
    return (incoming,) + pool, base + want


s = Entry("system", "system", old[:system])
f = Entry("fork-1", "fork", old[:fork])
h = Entry("history-1", "history", old)
h2 = Entry("history-2", "history", edit, revision=2)
next_fork = Entry("fork-2", "fork", edit[:fork], revision=2)
p1, p2 = (s, h, f), (s, h2, h)
check("first occupancy", CAP - used(p1) == first[2])
check("held-out second occupancy", CAP - used(p2) == second[2])
check("neither permits full copy-on-write staging", all(
    stage(p, next_fork) == (p, used(p)) for p in (p1, p2)))
check("unpark system then park a history would evict oldest fork",
      used((h2, h, f)) > CAP and used((h2, h)) <= CAP and used(p2) <= CAP)

receipt = (f.scope(), 1, f.name, f.kind)
live = release(p1, receipt, next_fork)
check("separate committed retirement", live == (s, h))
after, peak = stage(live, next_fork)
check("new fork fits", after == (next_fork, s, h) and peak == used(after) <= CAP)
check("suffix-only change uses new fork", reuse(after, edit[:-1] + b"q") == fork)
check("early edit before system reinsert", reuse((h, f), edit) == 0)
check("early edit after system reinsert", reuse(p1, edit) == system)
check("owner and shape gate exact lookup", reuse(after, edit, owner=2) ==
      reuse(after, edit, shape="media") == 0)
check("last prefix byte matters", reuse(after, edit[:fork-1] + b"x") == system)
check("first suffix byte can change", reuse(after, edit[:fork] + b"x") == fork)
check("fork receipt cannot remove history", release(p2, receipt, next_fork) == p2)
history_receipt = (h.scope(), 1, h.name, h.kind)
check("explicit obsolete history frees space in second case",
      stage(release(p2, history_receipt, next_fork), next_fork)[0] == (next_fork, s, h2))
check("system state protected", release(p1, (s.scope(), 1, s.name, s.kind), next_fork) == p1)
check("no release on speculation", release(p1, None, next_fork) == p1)
ambiguous = (f, replace(f, pinned=True))
check("ambiguous retirement", release(ambiguous, receipt, next_fork) == ambiguous)
for key, value in dict(owner=3, chat="two", document="B", revision=2, shape="media",
                       pinned=True, kind="unknown", name="other").items():
    distinct = (s, h, replace(f, **{key: value}))
    kept = release(distinct, receipt, next_fork)
    check(f"preserve distinct {key}", kept == distinct and stage(kept, next_fork)[0] == distinct)
for key, value in dict(owner=3, chat="two", document="B", revision=1, shape="media").items():
    successor = replace(next_fork, **{key: value})
    check(f"reject successor with changed {key}", release(p1, receipt, successor) == p1)
for key in ("chat", "document"):
    anonymous = replace(f, **{key: ""})
    successor = replace(next_fork, **{key: ""})
    missing = (anonymous.scope(), 1, f.name, f.kind)
    check(f"reject missing {key}", release((anonymous,), missing, successor) == (anonymous,))
for fault, delta in (("abort-before", 0), ("allocation", size // 2), ("abort-after-copy", size)):
    result, high = stage(live, next_fork, fault)
    check(fault, result is live and high == used(live) + delta <= CAP)
other = replace(f, document="B", name="other", prefix=b"z" * fork)
pair = (f, other, s)
check("two competing forks fit, third cannot displace either", used(pair) <= CAP
      and stage(pair, next_fork)[0] == pair and reuse(pair, other.prefix) == fork)
check("independent document survives retirement",
      stage(release(pair, receipt, next_fork), next_fork)[0] == (next_fork, other, s))
spare = CAP - used(live) - size
check("busy writer exact budget", stage(live, next_fork, busy=spare) == (after, CAP))
check("busy writer one byte too many", stage(live, next_fork, busy=spare+1)[0] == live)

print(json.dumps({
    "recorded": {"cached": cached, "declines": [first, second], "evictions": evidence["evictions"]},
    "cpu_hypothesis_only": {
        "cap_parked_payload_bytes": CAP, "fixed": fixed, "per_row": stride,
        "system": s.cost(), "history": h.cost(), "fork": size,
        "peak_if_all_old_retained": [used(pool)+size for pool in (p1, p2)],
        "peak_after_separate_release": peak,
        "scope": "Synthetic identities and one byte per simulated position. No actual snapshots, model, allocator or timing."
    },
    "passed": len(checks), "checks": checks
}, indent=2))
