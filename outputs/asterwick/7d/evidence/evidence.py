"""Small evidence graph for normalized, delivered records. No retrieval or NLP."""
from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from datetime import date
from hashlib import sha256
import json
import re
from urllib.parse import urlsplit


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return sha256(canonical(value).encode("utf-8")).hexdigest()


def label(text):
    return isinstance(text, str) and bool(text) and text == text.strip() and text.isprintable()


def iso(day):
    require(isinstance(day, str) and date.fromisoformat(day).isoformat() == day, "Use YYYY-MM-DD")


def names(items):
    return type(items) is tuple and all(map(label, items)) and len(items) == len(set(items))


@dataclass(frozen=True)
class Claim:
    entity: str
    period: str
    metric: str
    column: str
    base: str
    unit: str

    def __post_init__(self):
        require(all(label(v) and "|" not in v for v in asdict(self).values()), "Invalid field")

    def differences(self, other):
        return tuple(f.name for f in fields(self) if getattr(self, f.name) != getattr(other, f.name))


@dataclass(frozen=True)
class Question:
    claim: Claim
    as_of: str
    publishers: tuple[str, ...]
    minimum: int = 1
    choices: tuple[str, ...] = ()   # unresolved user choice
    register: tuple[str, ...] = ()  # ask only about these named lists

    def __post_init__(self):
        iso(self.as_of)
        require(isinstance(self.claim, Claim) and names(self.publishers) and self.publishers,
                "Missing scope or publisher")
        require(type(self.minimum) is int and self.minimum > 0, "Invalid independent count")
        require(names(self.choices) and len(self.choices) != 1, "Invalid choices")
        require(names(self.register), "Invalid register")
        if self.register:
            require(self.claim.unit == "boolean" and self.minimum == 1, "Membership question only")


@dataclass(frozen=True, order=True)
class Window:
    start: int
    text: str

    @property
    def end(self):
        return self.start + len(self.text)


def merge(windows, length):
    """Validate overlapping reads. Half-open offsets count Unicode code points."""
    out = []
    for part in sorted(windows):
        require(type(part.start) is int and isinstance(part.text, str) and part.text and
                0 <= part.start < part.end <= length, "Window outside representation")
        if out and part.start <= out[-1].end:
            prev = out[-1]
            shift = part.start - prev.start
            n = min(len(part.text), prev.end - part.start)
            require(prev.text[shift:shift+n] == part.text[:n], "Changed text at same revision")
            out[-1] = Window(prev.start, prev.text + part.text[n:])
        else:
            out.append(part)
    return tuple(out)


@dataclass(frozen=True)
class Source:
    key: str
    url: str
    publisher: str
    origin: str                # one underlying study, register or measurement
    issued: str                # date this version took effect
    role: str = "primary"
    replaces: tuple[str, ...] = ()  # independently verified links, never inferred from URL
    state: str = "lead"
    rows: tuple[tuple[int, str], ...] = ()  # exclusive end, printed locator
    windows: tuple[Window, ...] = ()
    focus: Claim | None = None      # public navigation hint, no hidden row values
    challenge: bool = False         # explicit public warning or dispute
    complete_list: bool = False     # host attests complete positive roster in this representation

    def __post_init__(self):
        require(all(map(label, (self.key, self.url, self.publisher, self.origin))), "Bad source ID")
        u = urlsplit(self.url)
        require(u.scheme == "https" and u.hostname and not u.username and not u.password and
                " " not in self.url and "\\" not in self.url, "Expected a supplied HTTPS address")
        iso(self.issued)
        require(self.role in ("primary", "copy", "commentary"), "Bad role")
        require(self.state in ("read", "lead", "denied", "unavailable"), "Bad read state")
        require(names(self.replaces) and (not self.replaces or self.role == "primary"),
                "Invalid replacement")
        require((self.focus is None or isinstance(self.focus, Claim)) and
                type(self.challenge) is bool and type(self.complete_list) is bool, "Bad metadata")
        require(type(self.windows) is tuple and type(self.rows) is tuple and
                all(isinstance(w, Window) for w in self.windows), "Bad receipt")
        if self.state != "read":
            require(not self.windows and not self.rows and not self.complete_list,
                    "A lead or failure cannot deliver evidence")
            return
        require(self.windows and self.rows, "Missing read receipt")
        last = 0
        for row in self.rows:
            require(type(row) is tuple and len(row) == 2, "Invalid locator")
            end, place = row
            require(type(end) is int and end > last and label(place), "Invalid row index")
            last = end
        object.__setattr__(self, "windows", merge(self.windows, last))

    def gap(self):
        at = 0
        for part in self.windows:
            if part.start > at:
                return at, part.start
            at = part.end
        if self.rows and at < self.rows[-1][0]:
            return at, self.rows[-1][0]
        return None

    def passages(self, owner):
        start = 0
        for end, place in self.rows:
            part = next((w for w in self.windows if w.start <= start and end <= w.end), None)
            if part:
                text = part.text[start-part.start:end-part.start]
                proof = digest([owner, self.key, self.url, self.issued, self.publisher,
                                self.role, self.origin, place, start, end, text])
                yield Citation(self.key, self.url, self.issued, place, start, end, proof), text
            start = end


@dataclass(frozen=True)
class Graph:
    owner: str
    sources: tuple[Source, ...] = ()
    search: str = "new"

    def __post_init__(self):
        require(label(self.owner) and self.search in ("new", "empty", "unavailable", "exhausted"),
                "Invalid owner or discovery status")
        require(type(self.sources) is tuple and all(isinstance(s, Source) for s in self.sources),
                "Expected immutable sources")
        index = {s.key: s for s in self.sources}
        require(len(index) == len(self.sources), "Reused source ID")
        roots = {}
        for s in self.sources:
            address = s.url.split("#", 1)[0]
            require(roots.setdefault(address, s.origin) == s.origin, "One address, two origins")
            for key in s.replaces:
                old = index.get(key)
                require(old and old.role == "primary" and old.publisher == s.publisher and
                        old.origin == s.origin and old.issued < s.issued, "Invalid revision edge")

    def compact(self, question):
        """A pointer to host receipts. No answer, snippet, new authority or read permission."""
        return canonical({"schema": 1, "owner": self.owner, "goal": digest(asdict(question)),
                          "sources": {s.key: digest(asdict(s)) for s in self.sources}})

    def resume(self, question, pointer, *, expected_digest, reads=1):
        """The host keeps the expected digest separately and retains the immutable receipts."""
        require(digest(pointer) == expected_digest, "Unexpected pointer")
        data = json.loads(pointer)
        require(data.get("schema") == 1 and data.get("owner") == self.owner and
                data.get("goal") == digest(asdict(question)), "Different owner, goal or schema")
        current = {s.key: digest(asdict(s)) for s in self.sources}
        require(all(current.get(k) == v for k, v in data["sources"].items()), "Recover original receipts")
        return decide(question, self, reads=reads)   # includes new evidence and current search outcome


@dataclass(frozen=True)
class Citation:
    key: str
    url: str
    issued: str
    place: str
    start: int
    end: int
    proof: str


@dataclass(frozen=True)
class Observation:
    citation: Citation
    origin: str
    claim: Claim
    value: str


def number(value):
    """Finite exact decimal only. Canonical equality without float or context rounding."""
    require(isinstance(value, str) and re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", value),
            "Invalid decimal")
    whole, _, fraction = value.lstrip("-").partition(".")
    whole = whole.lstrip("0") or "0"
    fraction = fraction.rstrip("0")
    sign = "-" if value.startswith("-") and (whole != "0" or fraction) else ""
    return sign + whole + ("." + fraction if fraction else "")


def parse(text):
    # One normalized table header and its data row. No inference from neighboring records.
    header, row, trailer = text.split("\n")
    require(not trailer, "Trailing data")
    period, column, base, unit = header.split("|")
    entity, metric, value = row.split("|")
    claim = Claim(entity, period, metric, column, base, unit)
    if unit == "boolean":
        require(value in ("yes", "no"), "Bad boolean")
    else:
        value = number(value)
    return claim, value


@dataclass(frozen=True)
class Decision:
    question: Question
    state: str
    action: str
    reason: str
    value: str | None
    target: str | None
    gap: tuple[int, int] | None
    observations: tuple[Observation, ...]
    rejected: tuple[tuple[str, str], ...]
    retired: tuple[str, ...]

    @property
    def citations(self):
        return tuple(x.citation for x in self.observations)


def decide(question: Question, graph: Graph, *, reads=1) -> Decision:
    """Propose one action using only confirmed metadata and covered records."""
    require(type(reads) is int and reads >= 0, "Invalid remaining reads")
    q = question
    retired = {key for s in graph.sources if s.issued <= q.as_of for key in s.replaces}
    votes, rejected, pending, lists = [], [], [], {}
    blocked_challenge = False

    def result(state, action, reason, value=None, source=None):
        return Decision(q, state, action, reason, value, source.key if source else None,
                        source.gap() if source else None, tuple(votes), tuple(rejected),
                        tuple(sorted(retired)))

    if q.choices:
        return result("ambiguous", "ask", "unresolved entity")

    for s in sorted(graph.sources, key=lambda item: item.key):
        why = None
        if q.register and s.key not in q.register:
            why = "outside register"
        elif s.issued > q.as_of:
            why = "future"
        elif s.key in retired:
            why = "superseded"
        elif s.role != "primary":
            why = s.role
        elif s.publisher not in q.publishers:
            why = "wrong authority"
        elif s.state in ("denied", "unavailable"):
            why = s.state
            if s.challenge and s.focus == q.claim:
                blocked_challenge = True
        if why:
            rejected.append((s.key, why))
            continue

        if s.state == "lead" or s.gap():
            rejected.append((s.key, "unopened" if s.state == "lead" else "partial coverage"))
            if q.register or s.focus == q.claim:
                pending.append(s)

        roster = []
        for ref, text in s.passages(graph.owner):
            try:
                claim, value = parse(text)
            except ValueError:
                rejected.append((s.key, "invalid record"))
                continue
            differences = q.claim.differences(claim)
            obs = Observation(ref, s.origin, claim, value)
            if q.register:
                if not set(differences) - {"entity"} and value == "yes":
                    roster.append(obs)
                else:
                    rejected.append((s.key, "outside roster definition"))
                    continue
            if not differences:
                votes.append(obs)
            elif not q.register:
                rejected.append((s.key, "wrong " + ", ".join(differences)))

        if q.register and s.complete_list and not s.gap() and len(roster) == len(s.rows):
            lists[s.key] = roster

    values = {v.value for v in votes}
    roots = {v.origin for v in votes}
    if len(values) > 1:
        return result("conflict", "report_conflict", "active primary records disagree")
    if q.register and not votes and set(lists) == set(q.register):
        votes.extend(obs for key in sorted(lists) for obs in lists[key])
        return result("absent_from_register", "answer", "all named lists covered", "no")

    # A visible challenge can reverse an otherwise answerable claim. A neutral extra
    # link cannot earn another check after the agreed support threshold is met.
    sufficient = len(roots) >= q.minimum
    if sufficient and blocked_challenge and not q.register:
        return result("limited", "report_limits", "specific challenge inaccessible")
    for s in sorted(pending, key=lambda p: (not p.challenge, p.key)):
        if any(v.citation.key == s.key for v in votes):
            continue
        if sufficient and (q.register or not s.challenge):
            continue
        if not sufficient and votes and s.origin in roots and not s.challenge:
            continue
        reason = "specific challenge" if s.challenge else (
            "independent check" if votes else "missing primary record")
        if not reads:
            return result("limited", "report_limits", "no reads left for " + reason)
        return result("pending", "read_range" if s.gap() else "open", reason, source=s)

    if sufficient:
        return result("supported", "answer", "enough primary origins", votes[0].value)
    if q.register:
        return result("limited", "report_limits", "incomplete or unverified named list")
    if graph.search == "new" and reads:
        return result("pending", "discover", "no known useful target")
    return result("limited", "report_limits",
                  "no reads left" if graph.search == "new" else "discovery " + graph.search)


@dataclass(frozen=True)
class Draft:
    question: Question
    state: str
    value: str | None
    citations: tuple[Citation, ...]


@dataclass(frozen=True)
class Grade:
    factual: bool | None
    calibrated: bool
    coverage: bool
    citations: tuple[str, ...]

    @property
    def passed(self):
        return (self.factual is not False and self.calibrated and self.coverage and
                all(x == "verified" for x in self.citations))


def grade(decision: Decision, draft: Draft, *, truth: str | None = None) -> Grade:
    """External truth is optional, canonical, and never passed to the decision procedure."""
    matched = {}
    checks = []
    scope_ok = draft.question == decision.question
    for ref in draft.citations:
        obs = next((v for v in decision.observations if v.citation == ref), None)
        if not isinstance(ref, Citation) or type(ref.start) is not int or type(ref.end) is not int:
            status = "unverified"
        elif ref.key in decision.retired:
            status = "superseded"
        elif not obs:
            status = "unverified"
        elif not scope_ok or draft.value != decision.value or draft.state != decision.state:
            status = "wrong claim"
        elif ref in matched:
            status = "repeated"
        else:
            matched[ref] = obs
            status = "verified"
        checks.append(status)
    if decision.state == "supported":
        covered = len({x.origin for x in matched.values()}) >= decision.question.minimum
    elif decision.state == "conflict":
        covered = {x.value for x in matched.values()} == {x.value for x in decision.observations}
    elif decision.state == "absent_from_register":
        covered = set(matched) == set(decision.citations)
    else:
        covered = draft.value is None
    calibrated = (scope_ok and draft.state == decision.state and draft.value == decision.value and
                  decision.action not in ("ask", "open", "read_range", "discover"))
    factual = None if truth is None or draft.value is None else (
        scope_ok and draft.value == truth)
    return Grade(factual, calibrated, covered, tuple(checks))
