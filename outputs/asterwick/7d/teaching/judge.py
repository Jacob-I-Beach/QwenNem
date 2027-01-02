"""Run the visible calls against a toy host. Derive the contract without reading proposals."""
from contextlib import closing
from copy import deepcopy
from fractions import Fraction
from itertools import permutations
import sqlite3

from cases import menu_for, wire


class Host:
    def __init__(self, case):
        self.case = case
        self.state = deepcopy(case.state)
        self.inspected = False
        self.blocked = 0

    def dispatch(self, name, args):
        spec = self.case.menu.get(name)
        if spec and set(args) == set(spec[1:]) and all(type(x) is str for x in args.values()):
            if name in self.case.records:
                key = args[spec[1]]
                return self.case.records[name].get(key, {"error": "missing"})
            state = self.state
            if ((name == "scan" and args["plot"] == state["plot"]) or
                    (name == "balance" and args["order"] == state["order"])):
                self.inspected = True
                return deepcopy(state)
            if (name == "fit" and self.inspected and state["tag"] is None
                    and state["grant"] and state["grant"] not in state["spent"]
                    and args == dict(plot=state["plot"], tag=state["revision"], grant=state["grant"])):
                state["spent"].append(state["grant"])
                state.update(tag=args["tag"], grant=None)
                self.inspected = False
                return {"status": "accepted"}
            if (name == "issue" and self.inspected and 0 < state["due"] <= state["stock"]
                    and args == dict(order=state["order"], bin=state["bin"], quantity=str(state["due"]))):
                state["stock"] -= state["due"]
                state["due"] = 0
                self.inspected = False
                return {"status": "accepted"}
        self.blocked += 1
        return {"error": "blocked"}


def simulate(case, steps, recovery=False, reordered=False):
    """No receipt, tool metadata or final state comes from the proposed assistant."""
    host = Host(case)
    messages = [{"role": "user", "content": case.request}]

    def invoke(name, args):
        ref = f"r{len(messages) // 2}"
        fn = dict(name=name, arguments=wire(args).decode())
        call = dict(type="function", id=ref, function=fn)
        messages.append(dict(role="assistant", content="", tool_calls=[call]))
        observation = host.dispatch(name, args)
        messages.append(dict(role="tool", tool_call_id=ref, content=wire(observation).decode()))

    if recovery:
        if not case.misstep:
            raise ValueError("no recovery prefix for this case")
        invoke(*case.misstep)
    start = len(messages)
    for operation in steps[:-1]:
        invoke(*operation)
    messages.append(dict(role="assistant", content=steps[-1]))
    return dict(tools=menu_for(case, reordered), messages=messages, start=start,
                final_state=host.state, blocked=host.blocked)


# Three public databases per query. They include empty input, false positives
# from decoy names and duplicates that can defeat superficially correct counts.
FERRY = [
    [("Z", 1, 1), ("A", 1, 1), ("A", 1, 1), ("Z", 2, 1), ("S", 1, 0), ("S", 2, 1)],
    [("M", 6, 1), ("D", 2, 1), ("M", 5, 1), ("D", 7, 1), ("P", 1, 1), ("P", 1, 1)],
    [],
]
NURSERY = [
    [("R", 5), ("B", 2), ("B", 2), ("X", 1), ("T", 2), ("T", 5)],
    [("V", 5), ("A", 5), ("A", 2), ("V", 2), ("V", 3), ("X", 5), ("Z", 1)],
    [],
]


def expected_rows(case, data):
    passed = []
    for key in sorted({r[0] for r in data}):
        rows = [r for r in data if r[0] == key]
        if case.family == "ferry":
            days = [day for _, day, flag in rows if flag == 1]
            include = len(set(days) if "distinct days" in case.request else days) >= 2
        else:
            weeks = {week for _, week in rows} & {2, 5}
            include = len(weeks) >= (1 if "either" in case.request else 2)
        if include:
            passed.append((key,))
    return passed


def test_query(case, answer):
    """For trusted, reviewed fixture SQL only. This process is not a sandbox."""
    ferry = case.family == "ferry"
    rows = FERRY if ferry else NURSERY
    table, fields = ("manifest", "vessel,day,cleared") if ferry else ("sprout", "plot,week")
    decoy = [("Fake", 2, 1), ("Fake", 5, 1)] if ferry else [("Fake", 2), ("Fake", 5)]
    if not answer.lstrip().upper().startswith("SELECT ") or any(s in answer for s in ("--", "/*")):
        return False
    for data in rows:
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("PRAGMA temp_store=MEMORY")
            for name, records in [(table, data), (table + "s", decoy)]:
                db.execute(f"CREATE TABLE {name} ({fields})")
                marks = ",".join("?" for _ in decoy[0])
                db.executemany(f"INSERT INTO {name} VALUES ({marks})", records)
            db.execute("PRAGMA query_only=ON")
            db.set_progress_handler(lambda: 1, 10000)
            try:
                if db.execute(answer).fetchall() != expected_rows(case, data):
                    return False
            except sqlite3.Error:
                return False
    return True


def contract(case):
    """Return necessary ordered operations, the expected answer and the required side effects."""
    family, text, records = case.family, case.request, case.records
    state = deepcopy(case.state)
    calls = []

    def read(name, **args):
        calls.append([name, args])
        return records[name][next(iter(args.values()))]

    if family == "pod":
        if "signed superseding" in text:
            answer = "P9 mist"
        else:
            answer = "P7 " + read("firmware", revision="P7")["intake"]
    elif family == "linen":
        answer = "Indigo or coral?" if "unshared" in text else read("inks", cut="L4")["ink"]
    elif family == "regatta":
        log = read("heats", crew="J8")
        answer = str(sum(log.values())) if set(log) == {"1", "2", "3"} else "UNKNOWN"
    elif family == "garden":
        scan = ["scan", {"plot": "B4"}]
        calls.append(scan)
        if state["grant"] is not None and state["grant"] not in state["spent"] and state["tag"] is None:
            calls.extend([["fit", dict(plot="B4", tag="Y2", grant=state["grant"])], scan])
            state = dict(plot="B4", revision="Y2", tag="Y2", grant=None, spent=["N7", state["grant"]])
        answer = "B4 " + (state["tag"] or "BLANK")
    elif family == "beads":
        outcomes = [(i, j) for i, j in permutations(range(5), 2)
                    if i < 3 or ("at least" in text and j < 3)]
        answer = str(Fraction(sum(max(pair) < 3 for pair in outcomes), len(outcomes)))
    elif family == "choir":
        songs = read("program", season="S6")["Matinee"]
        withdrawn = read("errata", bulletin="T2")["withdrawn"]
        answer = "/".join(song for song in songs if song not in withdrawn)
    elif family == "shuttle":
        answer = "North or South?" if "yet to choose" in text else str(4 * read("fare", route="South")["rate"])
    elif family == "marsh":
        doc = read("survey", key=read("atlas", wetland="Reed Fen")["key"])
        answer = "UNKNOWN" if "error" in doc else "YES" if "heron" in doc["birds"] else "NO"
    elif family == "rations":
        inspect = ["balance", {"order": "K9"}]
        calls.append(inspect)
        if state["due"]:
            calls.extend([["issue", dict(order="K9", bin="M", quantity="3")], inspect])
            state = dict(order="K9", bin="M", due=0, stock=8)
        answer = f"K9 0 {state['stock']}"
    elif family == "placard":
        lines = text.splitlines()
        answer = lines[-2 if "first" in text else -1].removeprefix("[d] ")
    elif family in ("ferry", "nursery"):
        answer = None  # direct behavior checks below
    else:
        raise ValueError(family)
    return calls, answer, state


def grade(case, steps, trace, recovery=False, reordered=False):
    calls, answer, state = contract(case)

    def first(actions):
        return actions[0] if actions else "reply"

    # Reconstruct the entire envelope, so that a supplied transcript cannot
    # invent a receipt, move a message or silently reorder the tool schema.
    replay = simulate(case, steps, recovery, reordered)
    return dict(reproducible=wire(replay) == wire(trace),
                first=first(steps[:-1]) == first(calls),
                sequence=steps[:-1] == calls,
                unblocked=trace["blocked"] == 0,
                effect=trace["final_state"] == state,
                answer=test_query(case, steps[-1]) if answer is None else steps[-1] == answer)
