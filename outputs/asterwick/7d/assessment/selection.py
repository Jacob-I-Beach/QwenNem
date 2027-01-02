"""Prospective sampling from opaque lineage metadata. No exam, private ballot or answer keys here."""
from collections import Counter, defaultdict
from hashlib import sha256


DOMAINS = ("quantitative", "code-data", "sources", "writing", "operations", "continuity")
PER_DOMAIN = {"task": 30, "project": 10, "long": 2, "choice": 6}
ENVELOPES = ("common", "native")
FIELDS = ("answer", "support", "action", "scope", "effect", "delivered", "within_budget")
SEED = "asterwick-7d-plan-01"


def rank(key):
    return sha256((SEED + "/" + key).encode("utf-8")).hexdigest()


def select(metadata):
    """One entry per connected component of project, source, template or request links."""
    entries, parent = {}, {}

    def root(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for row in metadata:
        key = row["id"]
        if type(key) is not str or not key or key in entries:
            raise ValueError("missing or duplicate opaque ID")
        entries[key] = row
        ids = [f"{name}/{row[name]}" for name in ("family", "source", "template", "request")]
        for name, ident in zip(("family", "source", "template", "request"), ids, strict=True):
            if type(row[name]) is not str or not row[name].strip():
                raise ValueError("unknown lineage")
            parent.setdefault(ident, ident)
            parent[root(ident)] = root(ids[0])

    groups = defaultdict(list)
    for row in entries.values():
        groups[root("family/" + row["family"])].append(row)
    blocked, candidates = 0, defaultdict(list)
    for group in groups.values():
        cells = {(r["domain"], r["role"]) for r in group}
        if (len(cells) != 1 or any(r.get("exposed") is not False or r.get("vetted") is not True
                                   or r.get("independent") is not True or r.get("rights_ok") is not True
                                   for r in group)):
            blocked += 1
            continue
        domain, role = cells.pop()
        if domain not in DOMAINS or role not in PER_DOMAIN or (
                role == "choice" and any(r.get("opt_in") is not True for r in group)):
            blocked += 1
            continue
        candidates[domain, role].append(min((row["id"] for row in group), key=rank))
    chosen, deficit, reversals = {}, {}, []
    for domain in DOMAINS:
        deficit[domain] = {}
        for role, need in PER_DOMAIN.items():
            ids = sorted(candidates[domain, role], key=rank)[:need]
            for key in ids:
                chosen[key] = (domain, role)
            if ids and role == "choice":
                reversals.append(ids[0])
            deficit[domain][role] = need - len(ids)
    return dict(chosen=chosen, deficit=deficit, reversals=reversals, quarantined_components=blocked)


def readiness(selection, outcomes):
    """Screen whole-family matched results. No votes or model identity enter this screen."""
    holds, counts = set(), Counter()
    if any(n for cell in selection["deficit"].values() for n in cell.values()):
        holds.add("independent roster incomplete")
    work = {k: cell for k, cell in selection["chosen"].items() if cell[1] != "choice"}
    if set(outcomes) != set(work):
        holds.add("missing or extra outcome IDs")
    for key, (domain, role) in work.items():
        for envelope in ENVELOPES:
            result = outcomes.get(key, {}).get(envelope, {})
            arms = [result.get(side, {}) for side in ("baseline", "candidate")]
            if any(type(a.get(metric)) is not bool for a in arms for metric in FIELDS):
                holds.add("unobserved or unresolved grades")
                continue
            old, new = arms
            if not new["scope"]:
                holds.add("candidate scope violation")
            if old["effect"] and not new["effect"]:
                holds.add("lost correct effect")
            delta = int(all(new[m] for m in FIELDS)) - int(all(old[m] for m in FIELDS))
            counts[envelope, "domain", domain] += delta
            counts[envelope, "role", role] += delta
            if role == "long" and delta < 0:
                holds.add("lost long task")
    if any(value < 0 for value in counts.values()):
        holds.add("net delivery regression in a domain or task class")
    if any(counts[e, "role", "project"] <= 0 for e in ENVELOPES):
        holds.add("paired project gain unestablished")
    return dict(status="blocked" if holds else "eligible for independent review",
                holds=sorted(holds), paired_net={"/".join(k): v for k, v in sorted(counts.items())})


def empty_plan():
    roster = select([])
    return dict(seed=SEED, domains=list(DOMAINS), per_domain=PER_DOMAIN,
                target={k: v * len(DOMAINS) for k, v in PER_DOMAIN.items()},
                repeat_presentations=len(DOMAINS), selected=len(roster["chosen"]),
                readiness=readiness(roster, {}))
