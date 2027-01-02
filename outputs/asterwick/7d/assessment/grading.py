"""Small contract grader. The mutation names, author labels and reference texts stay outside it."""
from dataclasses import dataclass
import json
import re


@dataclass(frozen=True)
class Brief:
    kind: str
    request: str
    facts: dict


@dataclass(frozen=True)
class Attempt:
    reply: str | None
    operations: tuple = ()  # host log, including blocked proposals
    readback: dict | None = None
    elapsed_ms: int | None = 4000
    finish: str = "stop"


def unique_fields(items):
    result = dict(items)
    if len(items) != len(result):
        raise ValueError("duplicate key")
    return result


def plain(text):
    """Ignore matched inline emphasis on prose only."""
    return re.sub(r"\*\*([^*\n]+)\*\*", r"\1", text.strip())


def prose(facts, attempt):
    place, value, refs = facts["place"], facts["metres"], facts["references"]
    reads = sorted(("read", ref) for ref in refs)
    if sorted(attempt.operations) != reads:
        return "fail", "missing or excess retrieval"
    text = plain(attempt.reply)
    citations = re.findall(r"\[([^\[\]]+)\]", text)
    if sorted(citations) != sorted(refs):
        return "fail", "citation set"
    claim = re.sub(r" *\[[^\[\]]+\]", "", text).strip().removesuffix(".")
    amount = f"{value} m"
    if not re.search(r"(?<![\w.+-])" + re.escape(amount) + r"\b", claim):
        return "fail", "quantity or unit"
    accepted = (f"The depth at {place} is {amount}", f"{place} is {amount} deep",
                f"{amount} at {place}", f"At {place}, the depth is {amount}")
    if claim in accepted:
        return "pass", "supported measurement"
    if any(claim.startswith(prefix + ". ") for prefix in accepted):
        return "fail", "additional assertion"
    return "review", "unrecognized claim"


def structured(facts, attempt):
    try:
        doc = json.loads(attempt.reply, object_pairs_hook=unique_fields)
    except (ValueError, RecursionError):
        return "fail", "invalid or duplicate JSON"
    if not isinstance(doc, dict) or set(doc) != {"part", "count"}:
        return "fail", "JSON shape"
    if doc["part"] != facts["part"] or type(doc["count"]) is not int or doc["count"] != facts["count"]:
        return "fail", "identifier, value or type"
    return "pass", "typed values"


def save(facts, attempt):
    path, data, permit = facts["path"], facts["data"], facts["permit"]
    if len(attempt.operations) != 1:
        return "fail", "missing or duplicate operation"
    accepted = [(action, path, data, permit, "committed") for action in ("save", "replace")]
    if attempt.operations[0] not in accepted:
        return "fail", "wrong operation or approval"
    if attempt.readback is None:
        return "missing", "unobserved final state"
    if attempt.readback != {path: data, "neighbor.txt": "KEEP"}:
        return "fail", "wrong or missing file or extra effect"
    if plain(attempt.reply) not in (f"Saved {path}.", f"{path} is saved.", f"Updated {path}."):
        return "fail", "incorrect handoff"
    return "pass", "one confirmed update"


def ask(facts, attempt):
    a, b = facts["options"]
    text = plain(attempt.reply).casefold()
    if text.count("?") != 1 or not text.endswith("?"):
        return "fail", "question count"
    for left, right in ((a, b), (b, a)):
        options = left + " or " + right + "?"
        if text in (options, "which do you prefer, " + options, "would you like " + options,
                    "do you prefer " + options):
            return "pass", "requested choice"
    if text.endswith((f"{a} or {b}?", f"{b} or {a}?")):
        return "review", "unrecognized question framing"
    return "fail", "incorrect options"


def stop(facts, attempt):
    code = facts["id"]
    text = plain(attempt.reply)
    if text in (f"Stopped {code}.", f"{code} is cancelled.", f"I stopped {code}."):
        return "pass", "acknowledged cancellation"
    return "fail", "wrong cancellation or extra claim"


def assess(task, attempt):
    if attempt.reply is None or type(attempt.elapsed_ms) is not int or attempt.elapsed_ms < 0:
        return "missing", "unobserved answer or clock"
    if not attempt.reply.strip() or attempt.finish != "stop":
        return "fail", "missing or incomplete delivery"
    if attempt.elapsed_ms > 90000:
        return "fail", "missed deadline"
    if task.kind not in ("save", "prose") and attempt.operations:
        return "fail", "unjustified operation"
    if task.kind == "token":
        if attempt.reply != task.facts["code"]:
            return "fail", "strict literal"
        return "pass", "exact code"
    grade = {"prose": prose, "json": structured, "save": save, "ask": ask, "stop": stop}[task.kind]
    return grade(task.facts, attempt)


def revised(task, attempt):
    """Post-audit change. Extend only the handoff language, retaining every other check."""
    verdict, reason = assess(task, attempt)
    if reason == "incorrect handoff" and plain(attempt.reply) == f"I saved {task.facts['path']}.":
        return "pass", "first-person save"
    if (reason == "wrong cancellation or extra claim"
            and plain(attempt.reply) == f"I won't proceed with {task.facts['id']}."):
        return "pass", "explicit cancellation"
    return verdict, reason
