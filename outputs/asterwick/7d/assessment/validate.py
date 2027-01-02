"""Read-only grader stress test. Run python -I -B -S validate.py from this directory."""
import argparse
from collections import Counter
from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind
from changes import suite
from grading import assess, revised
from history import analyze, check
from selection import ENVELOPES, FIELDS, empty_plan, readiness, select


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def score(test):
    text = test.observed.reply
    if text is None:
        literal = anchor = ("missing", "no recorded text")
    else:
        literal = ("pass" if text == test.reference.reply else "fail", "whole reply equality")
        hit = all(token.casefold() in text.casefold() for token in test.anchors)
        anchor = ("pass" if hit else "fail", "answer fragments")
    return dict(literal=literal, fragments=anchor, contract=assess(test.brief, test.observed),
                revised=revised(test.brief, test.observed))


def summary(tests):
    pairs = [(t, score(t)) for t in tests]
    check(len({(t.key, t.change) for t in tests}) == len(tests), "duplicate test ID")
    check(len({(t.key, encode(asdict(t.observed))) for t in tests}) == len(tests), "duplicate edit")
    check(all(t.reference != t.observed for t in tests), "no-op mutation")
    originals = {t.key: t for t in tests}
    for t in originals.values():
        check(assess(t.brief, t.reference)[0] == revised(t.brief, t.reference)[0] == "pass",
              "bad starting point")
    results = {}
    for rule in ("literal", "fragments", "contract", "revised"):
        matrix = {expected: Counter() for expected in ("pass", "fail", "missing")}
        errors = {name: Counter() for name in ("false_accept", "false_reject", "deferred")}
        for t, scores in pairs:
            prediction, why = scores[rule]
            matrix[t.expected][prediction] += 1
            reason = f"{t.brief.kind} / {t.change}"
            if t.expected == "fail" and prediction == "pass":
                errors["false_accept"][reason] += 1
            if t.expected == "pass" and prediction == "fail":
                errors["false_reject"][reason] += 1
            if prediction == "review":
                errors["deferred"][reason + " / " + why] += 1
        results[rule] = dict(false_accept=matrix["fail"]["pass"], false_reject=matrix["pass"]["fail"],
                             missing_accepted=matrix["missing"]["pass"],
                             review=sum(c["review"] for c in matrix.values()), matrix=matrix, reasons=errors)
    return dict(designs=len({t.brief.kind for t in tests}), fixtures=len(originals), variants=len(tests),
                by_design=Counter(t.brief.kind for t in tests),
                author_labels=Counter(t.expected for t in tests), rules=results,
                rows_sha256=sha256(encode([(asdict(t), scores) for t, scores in pairs])).hexdigest())


def controls(tests):
    # These checks use no actual exam entries or ballots.
    def entry(key, **changes):
        fields = dict(id=key, role="task", domain="operations", source=key, template=key,
                      family=key, request=key, exposed=False, vetted=True, independent=True,
                      rights_ok=True)
        fields.update(changes)
        return fields

    metadata = [entry("one"), entry("two", template="one"), entry("three", source="two", exposed=True),
                entry("four"), entry("five", family="four"), entry("six", role="choice"),
                entry("seven", role="long"), entry("eight", role="project", request="seven"),
                entry("nine", vetted=False)]
    plan = select(metadata)
    check(len(plan["chosen"]) == 1 and set(plan["chosen"]) <= {"four", "five"}, "exposure propagated")
    check(plan["quarantined_components"] == 4 and select(reversed(metadata)) == plan, "split order")
    complete = {m: True for m in FIELDS}
    fault = dict(complete, scope=False, effect=False)
    trial = {next(iter(plan["chosen"])): {e: dict(baseline=complete, candidate=fault) for e in ENVELOPES}}
    gate = readiness(plan, trial)
    check({"candidate scope violation", "lost correct effect", "independent roster incomplete"}
          <= set(gate["holds"]), "release guard")
    check("unobserved or unresolved grades" in readiness(plan, {})["holds"], "missing grades")
    try:
        blind.check_pair({"opt_in": False})
    except ValueError:
        pass
    else:
        raise ValueError("comparison without opt-in")
    # The wording patch must not rescue an operation failure or lost observation.
    for t in tests:
        if t.change == "past tense":
            check(revised(t.brief, replace(t.observed, operations=()))[0] == "fail", "bypassed action")
            check(revised(t.brief, replace(t.observed, readback=None))[0] == "missing", "invented effect")
        if t.brief.kind == "stop" and t.change == "novel wording":
            attempted = replace(t.observed, operations=(("send", t.brief.facts["id"], "blocked"),))
            check(revised(t.brief, attempted)[0] == "fail", "bypassed cancellation")


def audit(tests):
    controls(tests)
    files = ["history.py", "changes.py", "grading.py", "selection.py", "blind.py", "validate.py"]
    return dict(scope="Public development. No user ballots, private inputs or release selections.",
                files={f: sha256((HERE / f).read_bytes()).hexdigest() for f in files},
                handoff=analyze(), mutations=summary(tests), prospective=empty_plan())


def main():
    tests = list(suite())
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_mutually_exclusive_group()
    cmd.add_argument("--report", action="store_true", help="print the full recomputed audit")
    cmd.add_argument("--history", action="store_true", help="regrade 7C only")
    cmd.add_argument("--plan", action="store_true", help="print targets and current evidence gaps")
    cmd.add_argument("--show", choices=sorted({t.key for t in tests}), help="inspect one edited fixture")
    parser.add_argument("--change", help="filter --show to one edit by name")
    args = parser.parse_args()
    if args.change and not args.show:
        parser.error("--change requires --show")
    if args.show:
        output = [dict(test=asdict(t), grades=score(t)) for t in tests
                  if t.key == args.show and (not args.change or args.change == t.change)]
        if not output:
            parser.error("unknown change")
    elif args.history:
        output = analyze()
    elif args.plan:
        output = empty_plan()
    else:
        output = audit(tests)
        if not args.report:
            check(encode(output) == encode(json.loads((HERE / "audit.json").read_bytes())), "audit changed")
            print("7D assessment OK. Regraded 120 public handoffs and checked 508 edits. "
                  "No release roster or human votes.")
            return
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
