"""Finish a single-field file lookup only after a matching successful read-back."""
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import time


REQUEST = re.compile(
    r"(?:please\s+)?(?:what(?:'s| is)(?: the)?|give me(?: the)?|return(?: the)?|report(?: the)?)\s+"
    r"(sha[- ]?256(?: (?:digest|hash|checksum))?|byte count|size in bytes)\s+(?:of|for)\s+"
    r"(?:the (?:file )?)?(?P<quote>[\x22\x27\x60]?)(?P<path>[\w-]+(?:[\\/][\w.-]+)*\.[\w-]+)"
    r"(?P=quote)[?.!]?(?:\s+(?:just (?:the )?(?:digest|hash|number)|"
    r"(?:digest|hash|digits|number) only)[.!]?)?", re.I)


def target(text):
    m = REQUEST.fullmatch(text.strip()) if isinstance(text, str) else None
    if m is None:
        return None
    return ("sha256" if m[1].lower().startswith("sha") else "bytes", Path(m["path"]).as_posix())


def turn(event):
    session, prompt = event.get("session_id"), event.get("prompt_id")
    if not (isinstance(session, str) and session and isinstance(prompt, str) and prompt):
        return None
    return sha256(json.dumps([session, prompt]).encode()).hexdigest()


def open_db(path):
    db = sqlite3.connect(path, timeout=3)
    db.execute("CREATE TABLE IF NOT EXISTS lookup (turn TEXT PRIMARY KEY, field TEXT, path TEXT, born REAL)")
    db.execute("CREATE TABLE IF NOT EXISTS proof (ticket TEXT PRIMARY KEY, turn TEXT, call TEXT, path TEXT, field TEXT, reply TEXT, born REAL)")
    return db


def on_submit(event, path):
    key = turn(event)
    if not key:
        return {}
    # Only the native declaration of what the human actually submitted can arm a finish.
    found = target(event.get("submitted_prompt"))
    with closing(open_db(path)) as db, db:
        db.execute("DELETE FROM lookup WHERE born < ? OR turn = ?", (time.time()-900, key))
        db.execute("DELETE FROM proof WHERE born < ? OR turn = ?", (time.time()-900, key))
        if not found:
            return {}
        db.execute("INSERT INTO lookup VALUES(?,?,?,?)", (key, *found, time.time()))
    return {"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":
        "The request is for one file property. Use verify_text_file on the named workspace-relative path. Its read-back supplies the answer."}}


def associate(event, database, ticket, args):
    call = event.get("tool_use_id") or event.get("tool_call_id")
    key = turn(event)
    if not key or not call or set(args) - {"path", "scope_ticket"} or not isinstance(args.get("path"), str):
        return
    relative = Path(args["path"]).as_posix()
    with closing(open_db(database)) as db, db:
        row = db.execute("SELECT field,path FROM lookup WHERE turn=? AND born>?", (key,time.time()-900)).fetchone()
        if row and row[1] == relative:
            db.execute("INSERT INTO proof VALUES(?,?,?,?,?,NULL,?)", (ticket,key,call,relative,row[0],time.time()))


def witnessed(path, ticket, result):
    with closing(open_db(path)) as db, db:
        row = db.execute("SELECT field,path FROM proof WHERE ticket=? AND born>?", (ticket,time.time()-900)).fetchone()
        if row and row[1] == Path(result["path"]).as_posix():
            db.execute("UPDATE proof SET reply=? WHERE ticket=?", (str(result[row[0]]),ticket))


def on_result(event, path):
    key = turn(event)
    call = event.get("tool_use_id") or event.get("tool_call_id")
    if not key or not call or not path.is_file():
        return {}
    with closing(open_db(path)) as db:
        row = db.execute("SELECT reply FROM proof WHERE turn=? AND call=? AND born>? AND reply IS NOT NULL",
                         (key,call,time.time()-900)).fetchone()
    return {"continue":False,"stopReason":"local-file-receipt/"+row[0]} if row else {}
