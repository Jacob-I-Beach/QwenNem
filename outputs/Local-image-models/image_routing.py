"""Route native image requests using the text submitted in the Desktop composer."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
import time
import uuid


BASE = Path(__file__).resolve().parent
DATABASE = BASE / "state" / "image-chat.sqlite3"
MODELS = {"photo": "Z-Image Photo", "wai": "WAI Illustrious"}
IMAGE_TOOL = "mcp__local_images__generate"
TOOL_GUIDANCE = (
    "For this local image request, call mcp__local_images__generate once with the "
    "requested subject and settings. Preserve the user's words and avoid adding a "
    "medium or model of your own. The Desktop card handles model selection and "
    "shows the image. If it is awaiting a choice, let the user use the card."
)
MODEL_NAMES = {
    "photo": r"\bz[\s-]?image(?:[\s-]?(?:turbo|photo))?\b|\bphoto(?:graphic)?\s+(?:model|pipeline)\b",
    "wai": r"\bwai(?:[\s-]+illustrious)?\b|\billustrious[\s-]+(?:xl|sdxl|model)\b",
}
STYLES = {
    "photo": r"\b(?:photo(?:s|graph|graphs|graphic|graphy)?|photo[- ]?real(?:istic|ism)?|hyper[- ]?realistic|realistic)\b",
    "wai": r"\b(?:anime|manga|cel[- ]shaded)\b",
}
MEDIUM = re.compile(
    r"\b(?P<photo>photo(?:graph)?|photographic (?:portrait|image))\s+of\b"
    r"|\b(?P<wai>(?:anime|manga)(?:[- ]style)?\s+(?:illustration|drawing|portrait|image|panel))\s+of\b"
)
IMAGE_REQUEST = re.compile(
    r"\b(?:draw|illustrate|render|photograph|paint|sketch)\b"
    r"|\b(?:make|create|generate|show|give|design|produce|want|need)\b.{0,95}?"
    r"\b(?:image|picture|photo(?:graph)?|art(?:work)?|portrait|illustration|drawing|poster|wallpaper|anime|manga|logo)\b",
    re.S,
)
IMAGE_FOLLOWUP = re.compile(
    r"\b(?:then|afterwards|afterward|after that|in addition|secondly|also|as well as)\b|"
    r"\b(?:explain|describe|summarize|compare|analyse|analyze|review|critique|research|search|"
    r"write|save|move|copy|email|send|publish|upload|tell me|give me (?:the|a) (?:prompt|caption|list)|"
    r"report|spreadsheet|readme|essay|poem|calculate|estimate|check|multiple images|two images|three images|"
    r"several images|variations|versions)\b|\band (?:make|give|create|build|list|provide|do|return|generate)\b|[?;]\s*\S",
    re.I,
)


def image_only(text):
    value = normalize(text)
    direct = re.match(r"^\s*(?:(?:please|can you|could you|would you|i want you to)\s+)*"
                      r"(?:use [^\n.!?;]{1,58}? to\s+)?(?:draw|illustrate|render|photograph|paint|sketch|make|"
                      r"create|generate|show|give|design|produce|i want|i need)\b", value)
    if re.search(r"\b(?:how (?:to|would|do)|how can i|instructions for|example prompt|do not generate|don't generate)\b", value):
        return False
    # For a simple request the completed card is the deliverable. Mixed or
    # uncertain intents retain the normal model continuation.
    return bool(direct and IMAGE_REQUEST.search(value) and not IMAGE_FOLLOWUP.search(value))
NEGATION = re.compile(
    r"\b(?:no|not|never|avoid|without|skip|except|exclude|instead of|rather than|don't (?:use|want|make)|do not (?:use|want|make))"
    r"(?:\s+(?:an?|the|any|using|it|look|like|use|make|to|be|in|style|of|strictly|too|local|more|very)){0,5}"
    r"(?:\s+(?:photos?|photorealistic|anime|manga|wai|z-image)\s+(?:or|and|nor))?\s*$"
)
ASK = re.compile(r"\b(?:ask me|let me (?:pick|choose)|show (?:me )?(?:the |a )?(?:picker|model choices)|no\b[^,;.?!]{0,48}\bpreference)\b")
SUBJECT_WORDS = re.compile(
    r"\b(?:anime|manga)(?:[- ]style)?[- ](?:figurine|figure|toy|collectible|dvd|convention|bookshop|bookstore|book(?! cover)|shop|store)s?\b"
    r"|\bphoto[- ](?:album|booth|frame|studio|lab|printer|editor)s?\b"
    r"|\brealistic (?:lighting|proportions|budget|timeline|dimensions|physics|anatomy)\b"
)


def normalize(value):
    return value.casefold().replace("’", "'").translate(str.maketrans("‐‑–—", "----"))


def style_for(raw):
    """An explicit model wins. Ask when the requested medium is absent or mixed."""
    value = normalize(raw)
    # Text to be painted on an object is part of the subject.
    value = re.sub(r"""\b(?:says?|reads?|words?|text|caption|label|titled?|saying|reading)\s*[:=]?\s*(?:"[^"]*"|“[^”]*”|'[^']*')""", " ", value)
    if ASK.search(value):
        return None

    def negated(match):
        return NEGATION.search(value[max(0, match.start() - 100):match.start()])

    names = {model: list(re.finditer(pattern, value)) for model, pattern in MODEL_NAMES.items()}
    named = {model for model, hits in names.items() if any(not negated(m) for m in hits)}
    if named:
        return next(iter(named)) if len(named) == 1 else None
    excluded = {model for model, hits in names.items() if any(negated(m) for m in hits)}
    value = SUBJECT_WORDS.sub("subject", value)
    matches = {model: [m for m in re.finditer(pattern, value) if not negated(m)]
               for model, pattern in STYLES.items() if model not in excluded}
    styles = {model for model, occurrences in matches.items() if occurrences}
    if len(styles) == 1:
        return next(iter(styles))
    if len(styles) == 2:
        medium = MEDIUM.search(value)
        if medium and not negated(medium):
            # A photographed manga book or an anime drawing of a photo is a
            # single medium. An explicit second treatment still needs a choice.
            other = "wai" if medium.lastgroup == "photo" else "photo"
            if all(m.start() >= medium.end() for m in matches[other]):
                tail = value[medium.end():]
                if not re.search(r"\b(?:style|styles|half|blend|versus|vs|mix|rendered|hybrid|or)\b", tail):
                    return medium.lastgroup
    return None


@contextmanager
def connect(path=None):
    path = Path(path or DATABASE)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS turns (
                session TEXT NOT NULL, prompt_id TEXT NOT NULL, route TEXT, updated REAL NOT NULL,
                PRIMARY KEY (session, prompt_id));
            CREATE TABLE IF NOT EXISTS tickets (
                id TEXT PRIMARY KEY, call_key TEXT UNIQUE, route TEXT, created REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS image_only_turns (
                session TEXT NOT NULL, prompt_id TEXT NOT NULL, at REAL NOT NULL,
                PRIMARY KEY (session,prompt_id));
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, ticket TEXT UNIQUE, prompt TEXT NOT NULL,
                width INTEGER NOT NULL, height INTEGER NOT NULL, seed INTEGER NOT NULL,
                state TEXT NOT NULL, model TEXT, updated REAL NOT NULL, result TEXT);
        """)
        yield db
        db.commit()
    finally:
        db.close()


def digest(*parts):
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()


def route_hook(event, path=None):
    kind = event.get("hook_event_name")
    session_id = event.get("session_id")
    if not isinstance(session_id, str) or not session_id:
        return {}
    session = digest(session_id)
    prompt_id = event.get("prompt_id") or ""
    now = time.time()
    if kind == "UserPromptSubmit":
        # Qwen Desktop declares the original composer text separately from
        # attachments, prompt expansions, and model-generated voice handoffs.
        original = event.get("submitted_prompt")
        original = original if isinstance(original, str) else ""
        route = style_for(original)
        finish_intent = original
        if not finish_intent:
            # Some human steers lack the explicit composer declaration. A
            # plain single-line request can finish at its own verified card;
            # it still cannot silently choose a particular image model.
            candidate = event.get("prompt")
            source = event.get("source")
            if (isinstance(candidate,str) and 0 < len(candidate) <= 1200
                    and not re.search(r"[\n<>]|@\w+://",candidate)
                    and not (isinstance(source,dict) and source.get("session_id"))):
                finish_intent = candidate
        if prompt_id:
            with connect(path) as db:
                db.execute("DELETE FROM turns WHERE updated < ?", (now - 86400,))
                db.execute("DELETE FROM tickets WHERE created < ?", (now - 86400,))
                db.execute("DELETE FROM image_only_turns WHERE at<? OR (session=? AND prompt_id=?)",
                           (now-86400,session,prompt_id))
                db.execute("DELETE FROM turns WHERE session=? AND prompt_id=?", (session,prompt_id))
                if route:
                    db.execute("INSERT INTO turns VALUES (?, ?, ?, ?)", (session, prompt_id, route, now))
                if image_only(finish_intent):
                    db.execute("INSERT INTO image_only_turns VALUES (?,?,?)", (session,prompt_id,now))
        if IMAGE_REQUEST.search(normalize(original)):
            return {"hookSpecificOutput": {"hookEventName": kind, "additionalContext": TOOL_GUIDANCE}}
        return {}

    if kind == "PostToolUse" and event.get("tool_name") == IMAGE_TOOL and prompt_id:
        call_id = event.get("tool_use_id") or event.get("tool_call_id")
        if not call_id: return {}
        with connect(path) as db:
            job=db.execute("""SELECT j.state,j.model FROM jobs j JOIN tickets t ON j.ticket=t.id
                JOIN image_only_turns u ON u.session=? AND u.prompt_id=?
                WHERE t.call_key=? AND u.at>?""",(session,prompt_id,digest(session,prompt_id,call_id),now-86400)).fetchone()
        if job and job["state"] == "ready":
            return {"continue":False,"stopReason":"Your image is ready in the chat card."}
        if job and job["state"] == "choose":
            return {"continue":False,"stopReason":"Choose an image model in the chat card."}
        return {}
    if kind != "PreToolUse" or event.get("tool_name") != IMAGE_TOOL:
        return {}
    args = dict(event.get("tool_input") or {})
    call_id = event.get("tool_use_id") or event.get("tool_call_id") or uuid.uuid4().hex
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        turn = db.execute("SELECT route FROM turns WHERE session=? AND prompt_id=? AND updated>?",
                          (session, prompt_id, now - 86400)).fetchone()
        route = turn["route"] if turn else None
        key = digest(session, prompt_id, call_id)
        db.execute("INSERT OR IGNORE INTO tickets VALUES (?, ?, ?, ?)", (uuid.uuid4().hex, key, route, now))
        args["routing_ticket"] = db.execute("SELECT id FROM tickets WHERE call_key = ?", (key,)).fetchone()[0]
    return {"hookSpecificOutput": {"hookEventName": kind, "updatedInput": args}}


if __name__ == "__main__":
    event = json.load(sys.stdin.buffer)
    print(json.dumps(route_hook(event), ensure_ascii=True))
