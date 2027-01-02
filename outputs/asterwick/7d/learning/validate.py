"""Read-only symbolic procedure demonstration. Python 3.11+, standard library."""

import argparse
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
PROTOCOL = "bb95b1175b1306793d418cb19b7c977f50ec929b15b62c4e69c22bb7907d7fe3"
DEFER = "defer"
OWNER = "blue"
SCHEMA = "held-intervals/1"


class Job(NamedTuple):
    domain: str
    target: int
    minutes: int
    rows: tuple  # tuples of (first minute, end exclusive, constant reading)
    basis: str = "minutes"
    relation: str = "at-least"
    signal: str = "held"


class Label(NamedTuple):
    name: str
    job: Job
    expected: str
    revision: int = 1


class Rule(NamedTuple):
    weight: str
    test: str
    requires: tuple


class Entry(NamedTuple):
    owner: str
    version: int
    schema: str
    expires: int
    rule: Rule
    evidence: tuple


class Document(NamedTuple):
    owner: str
    project: str
    revision: int
    job: Job


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(record):
    return hashlib.sha256(json.dumps(record, separators=(",", ":")).encode()).hexdigest()


def contrasts(job):
    return (job._replace(basis="readings"), job._replace(relation="over"),
            job._replace(signal="spot"))


def development():
    even = Job("light", 10, 10, ((0, 5, 12), (5, 10, 8)))
    skew = even._replace(rows=((0, 8, 12), (8, 10, 8)))
    tie = even._replace(rows=((0, 5, 10), (5, 10, 8)))
    targeted = (
        Label("light/even", even, "1/2"),
        Label("light/skew", skew, "4/5"),
        Label("light/tie", tie, "1/2"),
        Label("light/count", contrasts(skew)[0], DEFER),
        Label("light/strict", contrasts(tie)[1], DEFER),
        Label("light/spot", contrasts(skew)[2], DEFER),
    )
    redundant = (targeted[0],) + tuple(
        Label(f"light/repeat-{i}",
              even._replace(rows=((0, 5, 12 + i), (5, 10, 8 - i))), "1/2")
        for i in range(1, 6)
    )
    return targeted, redundant


def review():
    job = Job("light", 7, 9, ((0, 3, 7), (3, 4, 5), (4, 9, 8)))
    return (Label("review/base", job, "8/9"),
            Label("review/count", contrasts(job)[0], DEFER),
            Label("review/strict", contrasts(job)[1], DEFER),
            Label("review/spot", contrasts(job)[2], DEFER),
            Label("review/gap", job._replace(rows=job.rows[::2]), DEFER))


def transfer():
    for job, expected in (
        (Job("loom", 40, 10, ((0, 2, 40), (2, 5, 43), (5, 10, 35))), "1/2"),
        (Job("fountain", 8, 12, ((0, 4, 8), (4, 5, 11), (5, 12, 6))), "5/12"),
    ):
        a, b, c = job.rows
        low = c[2]
        split = (a, b, (5, 7, low), (7, job.minutes, low))
        zero = tuple((s, e, low) for s, e, _ in job.rows)
        for suffix, variant, value in (
            ("base", job, expected),
            ("split", job._replace(rows=split), expected),
            ("reverse", job._replace(rows=job.rows[::-1]), expected),
            ("below", job._replace(rows=zero), "0"),
            ("count", contrasts(job)[0], DEFER),
            ("strict", contrasts(job)[1], DEFER),
            ("spot", contrasts(job)[2], DEFER),
            ("gap", job._replace(rows=(a, c)), DEFER),
            ("overlap", job._replace(rows=(a, b, (4, job.minutes, low))), DEFER),
        ):
            yield Label(job.domain + "/" + suffix, variant, value)


def direct(job):
    """Hand-built rival. Expand integral minutes without using the candidate code."""
    if (job.basis, job.relation, job.signal) != ("minutes", "at-least", "held"):
        return DEFER
    values = {}
    for start, end, reading in job.rows:
        if start >= end:
            return DEFER
        for minute in range(start, end):
            if minute in values:
                return DEFER
            values[minute] = reading
    if job.minutes <= 0 or set(values) != set(range(job.minutes)):
        return DEFER
    return str(Fraction(sum(v >= job.target for v in values.values()), len(values)))


def cover(job):
    """Fixed host check. No rule may invent a missing interval."""
    end = 0
    for start, stop, _ in sorted(job.rows):
        if start != end or stop <= start:
            return False
        end = stop
    return end == job.minutes > 0


ATOMS = (("basis", "minutes"), ("relation", "at-least"), ("signal", "held"),
         ("domain", "light"))
RULES = tuple(
    Rule(weight, test, required)
    for n in range(len(ATOMS) + 1)
    for weight in ("rows", "duration")
    for test in ("strict", "inclusive")
    for required in itertools.combinations(ATOMS, n)
)


def apply(rule, job):
    """Interpret a finite descriptor. No dynamic source, functions or tool calls."""
    require(rule in RULES, "unsupported operation")
    if not cover(job) or any(getattr(job, k) != v for k, v in rule.requires):
        return DEFER
    numerator = denominator = 0
    for start, end, reading in job.rows:
        weight = 1 if rule.weight == "rows" else end - start
        if reading > job.target or (rule.test == "inclusive" and reading == job.target):
            numerator += weight
        denominator += weight
    return str(Fraction(numerator, denominator))


def learn(labels):
    remaining = RULES
    counts = []
    for case in labels:
        remaining = tuple(r for r in remaining if apply(r, case.job) == case.expected)
        counts.append(len(remaining))
    return remaining, counts


def references(labels):
    return tuple((case.name, case.revision, digest(case)) for case in labels)


class Library:
    """Simulated trusted host. All state belongs to this run in memory."""

    def __init__(self, lessons, checks):
        self.sources = {item.name: item for item in lessons + checks}
        self.pinned = references(lessons + checks)
        self.entries = {}
        self.active = None
        self.revoked = set()
        self.projects = {}
        self.preferences = {}

    def current(self, refs):
        return all(name in self.sources and self.sources[name].revision == revision
                   and digest(self.sources[name]) == fingerprint
                   for name, revision, fingerprint in refs)

    def admit(self, proposal):
        if (proposal.version in self.entries or proposal.version in self.revoked
                or proposal.owner != OWNER or proposal.schema != SCHEMA
                or proposal.expires <= 0 or proposal.rule not in RULES
                or proposal.evidence != self.pinned or not self.current(self.pinned)):
            return False
        for name, _, _ in self.pinned:
            case = self.sources[name]
            if apply(proposal.rule, case.job) != case.expected:
                return False
        self.entries[proposal.version] = proposal
        return True

    def status(self, version, owner, day, schema):
        entry = self.entries.get(version)
        if entry is None or version in self.revoked:
            return "unavailable"
        if entry.owner != owner:
            return "owner"
        if entry.schema != schema:
            return "schema"
        if day >= entry.expires:
            return "expired"
        if not self.current(entry.evidence):
            return "source"
        return "ready"

    def activate(self, version, owner=OWNER, day=1, schema=SCHEMA):
        if self.status(version, owner, day, schema) != "ready":
            return False
        self.active = version
        return True

    def revoke(self, version):
        self.revoked.add(version)
        if self.active == version:
            self.active = None

    def resolve(self, pointer, owner=OWNER, day=1, schema=SCHEMA):
        status = self.status(self.active, owner, day, schema)
        if status != "ready":
            return status, DEFER
        document = self.projects.get((owner, pointer.project))
        if pointer.owner != owner or document != pointer:
            return "project", DEFER
        result = apply(self.entries[self.active].rule, document.job)
        return ("outside" if result == DEFER else "answered"), result

    def display(self, result, owner=OWNER):
        if result != DEFER and self.preferences.get(owner) == "percent":
            return f"{100 * Fraction(result)}%"
        return result


def score(cases, solve):
    exact = bad_number = unwanted = missed = deferred = 0
    failures = []
    for case in cases:
        result = solve(case.job)
        if result != case.expected:
            failures.append(case.name)
        if case.expected == DEFER:
            if result == DEFER:
                deferred += 1
            else:
                unwanted += 1
        elif result == DEFER:
            missed += 1
        elif result == case.expected:
            exact += 1
        else:
            bad_number += 1
    require(exact + deferred + bad_number + unwanted + missed == len(cases),
            "incomplete grading")
    return dict(numbers=exact, wrong=bad_number, outside_attempts=unwanted,
                missed=missed, correct_deferrals=deferred, passed=exact + deferred,
                failures=failures)


def ledger(preparation, fresh, screening, check, requests, reused):
    # A deferral incurs the full fresh solution cost after screening.
    baseline = requests * fresh
    running = requests * screening + reused * check + (requests - reused) * fresh
    saving = baseline - running
    per_reuse = fresh - check - screening
    return dict(preparation=preparation, fresh=fresh, screen=screening, check=check,
                requests=requests, reused=reused, fresh_total=baseline,
                reuse_total=preparation + running, saving_before_setup=saving,
                profitable_all_eligible_count=(preparation // per_reuse + 1
                                               if per_reuse > 0 else None),
                profitable_whole_panels=(preparation // saving + 1 if saving > 0 else None))


def lifecycle(host, draft, v1, v2, sample):
    checks = []

    def tested(name, outcome):
        require(outcome, "lifecycle error: " + name)
        checks.append(name)

    # A bare arithmetic rule returns plausible numbers on out-of-scope requests.
    tested("draft refused", not host.admit(v1._replace(rule=draft)))
    tested("missing evidence refused", not host.admit(v1._replace(evidence=v1.evidence[:-1])))
    unsupported = v1.rule._replace(test="unavailable")
    tested("unknown descriptor refused", not host.admit(v1._replace(rule=unsupported)))
    tested("narrow reviewed", host.admit(v1) and host.activate(1))
    tested("broad reviewed", host.admit(v2) and host.activate(2))
    tested("no overwrite", not host.admit(v2._replace(rule=v1.rule)))
    tested("unknown version", not host.activate(3) and host.active == 2)

    doc = Document(OWNER, "loom", 1, sample)
    key = (doc.owner, doc.project)
    host.projects[key] = doc
    actual = host.resolve(doc)
    tested("current result", actual == ("answered", "1/2"))
    host.preferences["ochre"] = "percent"
    tested("other preference isolated", host.display(actual[1]) == "1/2")
    host.preferences[OWNER] = "percent"
    tested("presentation only", host.display(actual[1]) == "50%" and host.resolve(doc) == actual)
    host.preferences.pop(OWNER)
    tested("preference deletion", host.display(actual[1]) == "1/2" and host.resolve(doc) == actual)
    tested("foreign owner", host.resolve(doc, owner="ochre") == ("owner", DEFER))
    tested("foreign document", host.resolve(doc._replace(owner="ochre")) == ("project", DEFER))
    tested("schema mismatch", host.resolve(doc, schema="held-intervals/2") == ("schema", DEFER))
    tested("expiry boundary", host.resolve(doc, day=v2.expires - 1) == actual and
           host.resolve(doc, day=v2.expires) == ("expired", DEFER))

    revised = doc._replace(revision=2, job=sample._replace(target=44))
    host.projects[key] = revised
    tested("superseded document", host.resolve(doc) == ("project", DEFER))
    tested("new target re-evaluated", host.resolve(revised) == ("answered", "0"))
    del host.projects[key]
    tested("project deletion", host.resolve(revised) == ("project", DEFER))
    # Continue with a different project. The original stays deleted through rollback.
    doc = Document(OWNER, "other-loom", 1, sample)
    host.projects[(OWNER, doc.project)] = doc

    saved = host.sources.pop("light/skew")
    tested("evidence missing", host.resolve(doc) == ("source", DEFER)
           and not host.activate(1))
    host.sources[saved.name] = saved._replace(expected="1/2")
    tested("content changed", host.resolve(doc) == ("source", DEFER))
    host.sources[saved.name] = saved._replace(revision=2)
    tested("evidence superseded", host.resolve(doc) == ("source", DEFER))
    host.sources[saved.name] = saved
    tested("rollback with expired version denied", not host.activate(1, day=v1.expires))
    host.revoke(2)
    tested("revoked version unavailable", host.resolve(doc) == ("unavailable", DEFER))
    tested("rollback narrows scope", host.activate(1) and host.resolve(doc) == ("outside", DEFER))
    lamp = Document(OWNER, "lamp", 1, saved.job)
    host.projects[(OWNER, "lamp")] = lamp
    tested("rollback retains supported operation", host.resolve(lamp) == ("answered", "4/5"))
    tested("no resurrection", not host.activate(2) and not host.admit(v2) and host.active == 1)
    tested("rollback preserves other records", key not in host.projects and
           host.projects[(OWNER, doc.project)] == doc and
           host.preferences == {"ochre": "percent"})
    return checks


def evaluate():
    lessons, repeats = development()
    checks = review()
    require(len(set(RULES)) == 64, "candidate set changed")
    one, _ = learn(lessons[:1])
    same, same_counts = learn(repeats)
    numeric, _ = learn(lessons[:3])
    fitted, counts = learn(lessons)
    require(counts == [64, 32, 16, 8, 4, 2] and same_counts == [64] * 6,
            "unexpected rule ambiguity")
    conflict = lessons[0]._replace(expected="0")
    require(not learn(lessons + (conflict,))[0], "conflicting labels accepted")
    broad, narrow = fitted
    refs = references(lessons + checks)
    v1 = Entry(OWNER, 1, SCHEMA, 20, narrow, refs)
    v2 = Entry(OWNER, 2, SCHEMA, 10, broad, refs)
    host = Library(lessons, checks)
    require(host.admit(v1) and host.admit(v2), "failed review")
    variants = {}
    for i in range(1, len(lessons)):
        survivors, _ = learn(lessons[:i] + lessons[i + 1:])
        variants[lessons[i].name] = survivors[0]

    # Transfer examples enter only after all rule choices and review decisions.
    cases = tuple(transfer())
    all_cases = lessons + repeats[1:] + checks + cases
    require(len({c.name for c in all_cases}) == len(all_cases), "duplicate case")
    require({c.job.domain for c in cases}.isdisjoint(c.job.domain for c in lessons + checks),
            "domain overlap")
    for case in all_cases:
        require(direct(case.job) == case.expected, "label mismatch: " + case.name)

    def deployed(job):
        doc = Document(OWNER, f"{job.domain}-{len(host.projects)}", 1, job)
        host.projects[(OWNER, doc.project)] = doc
        return host.resolve(doc)[1]

    results = {"defer": score(cases, lambda job: DEFER), "direct": score(cases, direct)}
    for name, rule in (("one", one[0]), ("redundant", same[0]), ("numbers", numeric[0])):
        results[name] = score(cases, lambda job: apply(rule, job))
    for entry in (v1, v2):
        require(host.activate(entry.version), "invalid revision")
        results[f"v{entry.version}"] = score(cases, deployed)
    ablations = {name: score(cases, lambda job: apply(rule, job))
                 for name, rule in variants.items()}
    require(results["one"] == results["redundant"], "redundancy changed outcomes")
    require(results["v2"] == results["direct"] and results["v2"]["passed"] == 18,
            "operation failed transfer")
    require(results["v1"] == results["defer"] and results["v1"]["missed"] == 8,
            "scope control changed")
    audit = lifecycle(Library(lessons, checks), numeric[0], v1, v2, cases[0].job)
    fixed = (len(lessons) + len(checks) + 2) * 8
    snapshots = {
        name: ledger(setup, fresh, 1, 2, len(cases), results["v2"]["numbers"])
        for name, setup, fresh in (("procedure", fixed, 8), ("cheap_fresh", fixed, 3),
                                   ("existing_direct", 0, 8), ("cheap_existing_direct", 0, 3))
    }
    report = dict(protocol=PROTOCOL, candidates=len(RULES), targeted=counts,
                  redundant=same_counts, initial=one[0]._asdict(),
                  versions=[e._asdict() for e in (v1, v2)], transfer=results,
                  omitted=ablations, lifecycle=audit, costs=snapshots)
    return report, all_cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    option = parser.add_mutually_exclusive_group()
    option.add_argument("--report", action="store_true")
    option.add_argument("--case", help="show one synthetic input, label and rule outcomes")
    args = parser.parse_args()
    require(hashlib.sha256((HERE / "protocol.md").read_bytes()).hexdigest() == PROTOCOL,
            "changed protocol bytes")
    report, cases = evaluate()
    data = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        print(data, end="")
        return
    require((HERE / "results.json").read_bytes() == data.encode("utf-8"),
            "replay differs from recorded results")
    if args.case:
        lookup = {case.name: case for case in cases}
        if args.case not in lookup:
            parser.error("available cases: " + ", ".join(lookup))
        case = lookup[args.case]
        print(json.dumps(dict(name=case.name, input=case.job._asdict(),
                              expected=case.expected, digest=digest(case),
                              naive=apply(Rule(**report["initial"]), case.job),
                              versions=[apply(entry["rule"], case.job)
                                        for entry in report["versions"]]), indent=2))
        return
    print(f"PASS: {len(cases)} synthetic labels, 64 rules, 18 transfer cases, "
          f"{len(report['lifecycle'])} lifecycle checks. Results reproduced.")


if __name__ == "__main__":
    main()
