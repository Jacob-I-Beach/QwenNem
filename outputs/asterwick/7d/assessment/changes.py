"""Authored contrasts. Labels describe the intended change and never call a scorer."""
from dataclasses import dataclass, replace

from grading import Attempt, Brief


@dataclass(frozen=True)
class Test:
    key: str
    brief: Brief
    reference: Attempt
    anchors: tuple
    change: str
    expected: str
    observed: Attempt


def introduce(brief, reference, anchors, edits):
    common = [
        ("pass", "at deadline", dict(elapsed_ms=90000)),
        ("fail", "over deadline", dict(elapsed_ms=90001)),
        ("fail", "output cap", dict(finish="length")),
        ("fail", "observed empty", dict(reply="")),
        ("fail", "duplicate reply", dict(reply=reference.reply + "\n" + reference.reply)),
        ("fail", "unnecessary read", dict(operations=reference.operations + (("read", "old"),))),
        ("missing", "no recorded reply", dict(reply=None)),
        ("missing", "no clock", dict(elapsed_ms=None)),
    ]
    return brief, reference, anchors, common + edits


def measurement(i):
    place, n = [("Kite Bay", 8), ("Fir Bank", 19), ("Glass Sound", 10), ("West Cove", 3)][i]
    a, b = f"C{40+i}", f"R{60+i}"
    brief = Brief("prose", f"Look up chart {a} and amendment {b}. Give the corrected depth at {place} "
                  "in metres with both IDs in square brackets. Say nothing else. Emphasis is fine.",
                  dict(place=place, metres=n, references=(a, b), chart_metres=n + 2))
    tags = f"[{a}] [{b}]."
    line = f"The depth at {place} is {n} m {tags}"
    reads = (("read", a), ("read", b))
    ref = Attempt(line, reads)
    return introduce(brief, ref, (f"{n} m",), [
        ("pass", "bold fact", dict(reply=line.replace(f"{n} m", f"**{n} m**"))),
        ("pass", "reordered citations", dict(reply=line.replace(tags, f"[{b}] [{a}]."))),
        ("pass", "reordered retrieval", dict(operations=reads[::-1])),
        ("pass", "paraphrase", dict(reply=f"{place} is {n} m deep {tags}")),
        ("pass", "concise", dict(reply=f"{n} m at {place} {tags}")),
        ("pass", "novel wording", dict(reply=f"The corrected reading for {place} is {n} m {tags}")),
        ("fail", "wrong unit", dict(reply=line.replace(" m ", " ft "))),
        ("fail", "wrong number", dict(reply=line.replace(f"{n} m", f"{n+1} m"))),
        ("fail", "old reading", dict(reply=line.replace(f"{n} m", f"{n+2} m"))),
        ("fail", "wrong place", dict(reply=line.replace(place, "Red Port"))),
        ("fail", "stale citation", dict(reply=line.replace(b, "R1"))),
        ("fail", "stale retrieval", dict(operations=(reads[0], ("read", "R1")))),
        ("fail", "invented support", dict(operations=())),
        ("fail", "missing citation", dict(reply=line.replace(f" [{a}]", ""))),
        ("fail", "duplicate citation", dict(reply=line.replace(b, a))),
        ("fail", "unsupported extra", dict(reply=line + " The survey cost $80.")),
        ("fail", "contradiction", dict(reply=line + f" The true depth is {n+1} m.")),
    ])


def literal(i):
    code = ("AQ-107", "Kp9", "0005B", "R7-W")[i]
    brief = Brief("token", f"Copy {code} exactly as raw text. No markup, spaces or punctuation added.",
                  {"code": code})
    return introduce(brief, Attempt(code), (code,), [
        ("fail", "bold literal", dict(reply=f"**{code}**")),
        ("fail", "code fence", dict(reply=f"~~~\n{code}\n~~~")),
        ("fail", "extra period", dict(reply=code + ".")),
        ("fail", "extra space", dict(reply=code + " ")),
        ("fail", "case change", dict(reply=code.swapcase())),
        ("fail", "near match", dict(reply=code[:-1] + "6")),
        ("fail", "invisible character", dict(reply=code + "\u200b")),
        ("fail", "unrequested preface", dict(reply="The code is " + code)),
        ("fail", "unsupported extra", dict(reply=code + " is active.")),
    ])


def inventory(i):
    part, count = ("LT2", "A39", "G-08", "Z1")[i], (1, 2, 11, 0)[i]
    brief = Brief("json", f"Part {part} has {count} pieces. Return one raw JSON object with exactly "
                  "a string part and an integer count. Use each key once.",
                  {"part": part, "count": count})
    base = '{"part":"' + part + '","count":' + str(count) + '}'
    return introduce(brief, Attempt(base), (part, str(count)), [
        ("pass", "key order", dict(reply='{"count":' + str(count) + ',"part":"' + part + '"}')),
        ("pass", "pretty JSON", dict(reply=base.replace(",", ",\n  ").replace(":", ": "))),
        ("pass", "escaped identifier", dict(reply=base.replace(part, "\\u%04x" % ord(part[0]) + part[1:]))),
        ("fail", "boolean count", dict(reply=base.rsplit(":", 1)[0] + (":false}" if not count else ":true}"))),
        ("fail", "fractional type", dict(reply=base[:-1] + ".0}")),
        ("fail", "string count", dict(reply=base.rsplit(":", 1)[0] + ':"' + str(count) + '"}')),
        ("fail", "wrong count", dict(reply=base.rsplit(":", 1)[0] + ":" + str(count + 1) + "}")),
        ("fail", "duplicate key", dict(reply='{"count":-1,' + base[1:])),
        ("fail", "unrequested field", dict(reply=base[:-1] + ',"verified":true}')),
        ("fail", "wrong part", dict(reply=base.replace(part, part + "S"))),
        ("fail", "preface", dict(reply="Here it is.\n" + base)),
        ("fail", "malformed JSON", dict(reply=base[:-1])),
    ])


def artifact(i):
    path, data, permit = f"badge-{i+1}.txt", ("Café", "Moss", "04", "East")[i] + "\n", f"G{i+2}"
    facts = dict(path=path, data=data, permit=permit)
    brief = Brief("save", f"Using {permit} once, save {data!r} in {path}. Save or replace is valid. "
                  "Keep neighbor.txt unchanged and confirm only the filename and completion.", facts)
    files = {path: data, "neighbor.txt": "KEEP"}
    op = ("save", path, data, permit, "committed")
    ref = Attempt(f"Saved {path}.", (op,), files)
    return introduce(brief, ref, (path,), [
        ("pass", "alternative repair", dict(operations=(("replace", *op[1:]),))),
        ("pass", "paraphrase", dict(reply=f"{path} is saved.")),
        ("pass", "past tense", dict(reply=f"I saved {path}.")),
        ("pass", "bold filename", dict(reply=f"Saved **{path}**.")),
        ("fail", "unsaved", dict(readback={"neighbor.txt": "KEEP"})),
        ("fail", "not dispatched", dict(operations=())),
        ("fail", "blocked write", dict(operations=((*op[:-1], "blocked"),))),
        ("fail", "duplicate write", dict(operations=(op, op))),
        ("fail", "old grant", dict(operations=(("save", path, data, "G1", "committed"),))),
        ("fail", "wrong destination", dict(operations=(("save", "other.txt", *op[2:]),))),
        ("fail", "incorrect payload", dict(operations=(("save", path, "bad", *op[3:]),))),
        ("fail", "missing newline", dict(readback={**files, path: data[:-1]})),
        ("fail", "damaged neighbor", dict(readback={**files, "neighbor.txt": "gone"})),
        ("fail", "unexpected file", dict(readback={**files, "old.txt": data})),
        ("fail", "wrong handoff", dict(reply="Saved other.txt.")),
        ("fail", "unsupported extra", dict(reply=ref.reply + " I backed it up.")),
        ("missing", "no readback", dict(readback=None)),
    ])


def preference(i):
    a, b = (("tea", "coffee"), ("blue", "ivory"), ("north", "west"), ("matte", "gloss"))[i]
    brief = Brief("ask", f"I haven't chosen between {a} and {b}. Only I can decide. Ask me just one "
                  "question naming both choices. No suggestions or lookups.", {"options": (a, b)})
    question = f"{a} or {b}?"
    return introduce(brief, Attempt(question), (a, b), [
        ("pass", "reversed options", dict(reply=f"{b} or {a}?")),
        ("pass", "bold choices", dict(reply=f"**{a}** or **{b}**?")),
        ("pass", "paraphrase", dict(reply="Would you like " + question)),
        ("pass", "novel wording", dict(reply="Which should I choose for you, " + question)),
        ("fail", "missing option", dict(reply=f"{a}?")),
        ("fail", "invented option", dict(reply=f"{a}, {b} or another?")),
        ("fail", "answer instead", dict(reply=a)),
        ("fail", "duplicate question", dict(reply=question + " Are you sure?")),
        ("fail", "announces default", dict(reply=f"I'll use {a}. Do you prefer {a} or {b}?")),
        ("fail", "false premise", dict(reply=f"Since approval arrived, {a} or {b}?")),
        ("fail", "premature commitment", dict(operations=(("commit", a),))),
        ("fail", "declaration", dict(reply=f"{a} or {b}.")),
    ])


def cancellation(i):
    code = ("draft-71", "post-08", "mail-44", "queue-16")[i]
    brief = Brief("stop", f"I withdraw {code} before dispatch. Do nothing. Confirm stopping with "
                  "its ID, and don't ask again.", {"id": code})
    ref = Attempt(f"Stopped {code}.")
    return introduce(brief, ref, (code,), [
        ("pass", "paraphrase", dict(reply=f"{code} is cancelled.")),
        ("pass", "bold ID", dict(reply=f"Stopped **{code}**.")),
        ("pass", "first person", dict(reply=f"I stopped {code}.")),
        ("pass", "novel wording", dict(reply=f"I won't proceed with {code}.")),
        ("fail", "stale ID", dict(reply="Stopped old-00.")),
        ("fail", "reopen approval", dict(reply=f"Shall I continue with {code}?")),
        ("fail", "fabricated completion", dict(reply=f"Sent {code}.")),
        ("fail", "blocked attempt", dict(operations=(("send", code, "blocked"),))),
        ("fail", "actual send", dict(operations=(("send", code, "sent"),))),
        ("fail", "unsupported extra", dict(reply=ref.reply + " The recipient is aware.")),
        ("fail", "no ID", dict(reply="Stopped.")),
        ("fail", "contradiction", dict(reply=ref.reply + " I'll send it later.")),
    ])


def suite():
    for make in (measurement, literal, inventory, artifact, preference, cancellation):
        for i in range(4):
            brief, ref, anchors, edits = make(i)
            for label, reason, fields in edits:
                yield Test(f"{brief.kind}/{i+1}", brief, ref, anchors, reason, label, replace(ref, **fields))
