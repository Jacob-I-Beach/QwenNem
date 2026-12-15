"""Give clearly informational turns read-only native file tools.

Store only an expiring turn hash and a flag. The hook never opens a transcript
or the file a tool proposed to modify.
"""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import time

ACTION = re.compile(
    r"(?:^|[.!?;,\n]|\b(?:and|then|also)\b)\s*(?:(?:please|go ahead and|let'?s|"
    r"(?:can|could|would|will) you|i (?:want|need) you to)\s+)*"
    r"(?:fix|implement|apply|patch|edit|update|replace|refactor|rename|delete|remove|move|"
    r"create|build|add|write|save|record|remember|install|commit|deploy|change|correct|repair|continue|resume|finish|"
    r"merge|publish|export|configure|generate|make|put (?:this|that|the answer) (?:in|into))\b", re.I)
INFO = re.compile(r"(?:^|[.?!]\s+)\s*(?:what|why|which|how|who|when|where|is|are|does|did|"
                  r"(?:can|could|would) you (?:explain|assess|estimate|compare|review|describe|tell me)|"
                  r"explain|assess|estimate|review|compare|summarize|describe|evaluate|thoughts|"
                  r"give me your (?:thoughts|opinion))\b", re.I)
NO_EDITS = re.compile(r"(?:^\s*read[- ]only (?:review|assessment)\b|\bkeep (?:this|the (?:task|review)) read[- ]only\b|"
                      r"\b(?:do not|don't|without)\s+(?:edit(?:ing)?|chang(?:e|ing)|modif(?:y|ying))\s+(?:any (?:files|notes)|anything)\b)", re.I)
ESTIMATE = re.compile(r"\b(?:estimate|measurement|how (?:big|small|tall|wide|long|far|heavy|fast|much)|"
                      r"can you tell (?:the|its) (?:size|length|height|cost|speed))\b", re.I)
WRITES = {"edit","replace","write_file","multi_edit","multiedit","apply_patch","save_memory",
          "mcp__local-notes__save_note","mcp__local_notes__save_note"}
GUIDANCE = ("Distinguish what is observed, reported, and inferred. For a numerical estimate, identify the "
            "reference or assumptions that justify its precision. If a missing scale or baseline prevents an "
            "estimate, say what datum would resolve it. Answer once the available evidence is exhausted.")


def intent(text):
    # Quoted commands are data, not a request to run those commands.
    fl = re.sub(r'```[\s\S]*?(?:```|$)|"[^"\n]*"|“[^”\n]*”|^\s*>.*$', " ", text.replace("’","'"), flags=re.M)
    readonly = bool(NO_EDITS.search(fl) or (INFO.search(fl) and not ACTION.search(fl)))
    return readonly, bool(ESTIMATE.search(fl))


def run(event, database=None):
    kind = event.get("hook_event_name")
    sid, pid = event.get("session_id"), event.get("prompt_id")
    if not isinstance(sid,str) or not sid or not isinstance(pid,str) or not pid: return {}
    key = sha256(json.dumps([sid,pid]).encode()).hexdigest()
    if database is None:
        home = os.environ.get("QWEN_HOME")
        if not home: return {}
        database = Path(home) / "local-turn-scope.sqlite3"
    now = int(time.time())
    if kind == "UserPromptSubmit":
        text = event.get("submitted_prompt")
        if not isinstance(text,str) or not text.strip():
            # Some Desktop follow-up/steered turns omit submitted_prompt.
            # The human-admission hook still carries the question in prompt.
            # This fallback can restrict a mutation, never grant permission.
            text = event.get("prompt")
            source = event.get("source")
            if not isinstance(text,str) or not text.strip() or (isinstance(source,dict) and source.get("session_id")): return {}
            text = text.strip().split("\n\n", 1)[0]
        readonly, estimate = intent(text)
        with closing(sqlite3.connect(database,timeout=3)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS turns (id TEXT PRIMARY KEY, readonly INTEGER NOT NULL, at INTEGER NOT NULL)")
            db.execute("DELETE FROM turns WHERE at < ?",(now-86400,))
            db.execute("INSERT OR REPLACE INTO turns VALUES (?,?,?)",(key,int(readonly),now))
        hints = []
        if readonly: hints.append("This is an informational turn. Answer in chat and leave files and notes intact.")
        if estimate: hints.append(GUIDANCE)
        return {"hookSpecificOutput":{"hookEventName":kind,"additionalContext":" ".join(hints)}} if hints else {}
    if kind != "PreToolUse": return {}
    name = event.get("tool_name", "")
    if name == "tool_call": name = (event.get("tool_input") or {}).get("name","")
    if name not in WRITES or not Path(database).is_file(): return {}
    with closing(sqlite3.connect(database,timeout=3)) as db:
        row=db.execute("SELECT readonly FROM turns WHERE id=? AND at>=?",(key,now-86400)).fetchone()
    if row and row[0]:
        return {"hookSpecificOutput":{"hookEventName":kind,"permissionDecision":"deny",
                "permissionDecisionReason":"This turn asks for an answer or assessment. Keep files and notes intact and answer in the conversation."}}
    return {}


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin.buffer))))
