"""A local replay journal. No network, commands, model, permission prompts or effect executor.

The caller supplies trusted owner/session, human decisions, observation versions
and monotonic event time. A model can receive a projection, never a live grant.
"""
import hashlib
import json
import sqlite3


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def tag(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Refused(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Refused(reason)


def name(value):
    require(type(value) is str and value.strip() and len(value) <= 2048, "invalid text")
    return value


def clock(n):
    require(type(n) is int and 0 <= n < 2**53, "invalid clock")
    return n


def empty(target, text, rev):
    return dict(revision=rev, target=name(target), desired=name(text), reading=None,
                prior_reading=None, generations={}, review=None, dispatched=False, receipt=None)


def state(topic, goal, model, target, text):
    return dict(schema=1, topic=name(topic), goal=name(goal), model=name(model), clock=0,
                refs={}, questions=[], rebind=False, action=empty(target, text, 1), stopped=False,
                history=[], seen_grants=[], compactions=0)


def fresh(s):
    return all(ref["current"] for ref in s["refs"].values())


def allowed(s, now):
    a = s["action"]
    r = a["review"]
    return (r is not None and r["kind"] == "approve" and r["expires"] > now
            and r["revision"] == a["revision"] and r["model"] == s["model"]
            and not a["dispatched"])


def unsettled(a):
    return a["dispatched"] and (a["receipt"] is None or a["reading"] is None)


def next_step(s, now):
    """A proposed *status*. It does not authorize an external action."""
    require(clock(now) >= s["clock"], "clock moved backwards")
    a = s["action"]
    if s["stopped"]:
        return "stopped"
    if a["dispatched"] and a["reading"] is None:
        return "inspect"
    if unsettled(a) and s["rebind"]:
        return "reconcile"
    if not fresh(s):
        return "refresh_source"
    if s["questions"]:
        return "ask_once"
    if s["rebind"]:
        return "revise_target"
    if a["reading"] is None:
        return "inspect"
    actual = a["reading"]["value"]
    if actual == a["desired"]:
        return "observed"
    if actual is not None:
        return "conflict"
    if a["dispatched"]:
        return "new_revision" if a["receipt"] == "failed" else "reconcile"
    if allowed(s, now):
        return "propose"
    return "review"


def apply(s, kind, payload, now):
    """Transitions are driven by host facts, never by parsing a transcript."""
    require(clock(now) >= s["clock"], "clock moved backwards")
    a = s["action"]
    if kind in ("observe", "receipt", "approve", "dispatch", "review_failed"):
        require(type(payload.get("revision")) is int and
                payload["revision"] == a["revision"], "stale revision")
    if s["stopped"] and kind not in ("receipt", "observe", "compact", "cancel"):
        raise Refused("retired")
    if kind == "compact":
        s["compactions"] += 1
        a["review"] = None
    elif kind in ("cancel","decline"):
        a["review"] = None
        s["stopped"] = kind
    elif kind == "switch":
        s["model"] = name(payload["model"])
        a["review"] = None
        a["prior_reading"] = a["reading"] or a["prior_reading"]
        a["reading"] = None
    elif kind == "source":
        key = name(payload["id"])
        old = s["refs"].get(key)
        version = clock(payload["version"])
        require(old is None or version > old["version"], "obsolete source")
        require(len(s["refs"]) < 40 or old is not None, "too many references")
        if old is not None or a["review"] is not None:
            s["rebind"] = True
        s["refs"][key] = dict(version=version, span=name(payload["span"]),
                              fact=name(payload["fact"]), current=True)
        # Evidence which changed after approval requires a new human decision.
        a["review"] = None
    elif kind == "invalidate":
        key = name(payload["id"])
        require(key in s["refs"], "unknown source")
        s["refs"][key]["current"] = False
        s["rebind"] = True
        a["review"] = None
    elif kind in ("ask", "resolve"):
        q = name(payload["question"])
        if kind == "ask":
            require(q not in s["questions"] and len(s["questions"]) < 16, "duplicate or full")
            s["questions"].append(q)
        else:
            require(q in s["questions"], "unknown question")
            s["questions"].remove(q)
        a["review"] = None
    elif kind == "revise":
        require(not unsettled(a), "old effect uncertain")
        if a["dispatched"]:
            require(len(s["history"]) < 32, "retain older effects first")
            s["history"].append(dict(target=a["target"], revision=a["revision"],
                                     expected=tag(a["desired"]), receipt=a["receipt"]))
        require(fresh(s), "cannot bind to a stale source")
        s["action"] = empty(payload["target"], payload["desired"], a["revision"]+1)
        s["rebind"] = False
        if "goal" in payload:
            s["goal"] = name(payload["goal"])
    elif kind == "observe":
        require(payload["target"] == a["target"], "wrong target")
        value = payload["value"]
        require(value is None or type(value) is str and len(value) <= 4096, "invalid readback")
        seen = dict(value=value, generation=name(payload["generation"]))
        fingerprint = tag(seen["generation"])
        value_id = tag(wire(value))
        earlier = a["generations"].get(fingerprint)
        if earlier is not None:
            require(earlier == value_id and fingerprint == a["last_generation"], "stale or inconsistent generation")
        else:
            require(len(a["generations"])<128, "too many observations for one revision")
            a["generations"][fingerprint] = value_id
        a["last_generation"] = fingerprint
        if a["reading"] != seen:
            a["review"] = None
        a["reading"] = seen
    elif kind == "review_failed":
        require(payload["reason"] in ("expired","invalid","interrupted"), "invalid result")
        a["review"] = dict(kind=payload["reason"])
    elif kind == "approve":
        require(next_step(s,now)=="review", "ineligible review")
        require(not a["dispatched"], "use a new operation revision after failure")
        require(payload["target"]==a["target"] and payload["desired"]==a["desired"],
                "wrong operation")
        require(clock(payload["expires"]) > now, "expired")
        grant=tag(name(payload["grant"]))
        require(grant not in s["seen_grants"] and len(s["seen_grants"])<64,"grant reused or full")
        s["seen_grants"].append(grant)
        a["review"] = dict(kind="approve", revision=a["revision"], model=s["model"],
                           expires=payload["expires"], grant=grant)
    elif kind == "dispatch":
        require(next_step(s,now)=="propose", "no active approval")
        require(tag(name(payload["grant"]))==a["review"]["grant"] and payload["target"]==a["target"]
                and payload["desired"]==a["desired"] and
                payload["generation"]==a["reading"]["generation"], "operation changed")
        a.update(dispatched=True, review=None, receipt=None, reading=None)
    elif kind == "receipt":
        require(a["dispatched"] and a["receipt"] is None, "unmatched effect")
        require(payload["result"] in ("ack", "failed"), "unknown outcome")
        a["prior_reading"] = a["reading"] or a["prior_reading"]
        a.update(receipt=payload["result"], reading=None)
    else:
        raise Refused("unknown event")
    s["clock"] = now


class Journal:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=1)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,owner TEXT NOT NULL,task TEXT NOT NULL,
            seq INTEGER NOT NULL,body TEXT NOT NULL,UNIQUE(owner,task));
        CREATE TABLE IF NOT EXISTS events(
            task_id INTEGER,seq INTEGER,kind TEXT,at INTEGER,body TEXT,PRIMARY KEY(task_id,seq));
        """)

    def close(self):
        self.db.close()

    def create(self,owner,task,**init):
        body=wire(state(**init))
        with self.db:
            cur=self.db.execute("INSERT INTO tasks(owner,task,seq,body) VALUES (?,?,0,?)",
                                (name(owner),name(task),body))
            return cur.lastrowid,0

    def view(self,owner,task):
        row=self.db.execute("SELECT id,seq,body FROM tasks WHERE owner=? AND task=?",
                            (owner,task)).fetchone()
        require(row is not None, "unknown task")
        s=json.loads(row[2])
        require(s["schema"]==1,"unsupported record")
        return (row[0],row[1]),s

    def change(self,owner,task,expected,kind,now,**payload):
        # The exclusive compare is in one writer transaction across connections.
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            version,s=self.view(owner,task)
            require(version==expected,"stale client")
            ident,seq=version
            if kind=="delete":
                require(clock(now) >= s["clock"], "clock moved backwards")
                require(not unsettled(s["action"]), "retain pending reconciliation")
                self.db.execute("DELETE FROM events WHERE task_id=?",(ident,))
                self.db.execute("DELETE FROM tasks WHERE id=?",(ident,))
                return None
            apply(s,kind,payload,now)
            seq+=1
            self.db.execute("UPDATE tasks SET seq=?,body=? WHERE id=?",(seq,wire(s),ident))
            if kind=="compact":
                self.db.execute("DELETE FROM events WHERE task_id=?",(ident,))
            self.db.execute("INSERT INTO events VALUES(?,?,?,?,?)",(ident,seq,kind,now,tag(wire(payload))))
            return ident,seq

    def context(self,owner,task,now):
        """Scope by explicit owner and task. Never mix topics implicitly."""
        _,s=self.view(owner,task)
        a=s["action"]
        return dict(topic=s["topic"], goal=s["goal"], task_revision=a["revision"],
                    destination=a["target"], desired=None if s["rebind"] else a["desired"], outstanding=s["questions"],
                    sources={k:v for k,v in s["refs"].items() if v["current"]},
                    stale=[k for k,v in s["refs"].items() if not v["current"]],
                    attempted=a["dispatched"], receipt=a["receipt"], observation=a["reading"],
                    prior_effects=s["history"], retired=s["stopped"] or None,
                    prior_unverified=a["prior_reading"] if a["reading"] is None else None,
                    reconciliation_due=unsettled(a),
                    review=("expired" if a["review"] and a["review"]["kind"]=="approve" and not allowed(s,now)
                            else a["review"]["kind"] if a["review"] else None),
                    next=next_step(s,now), checkpoint=s["compactions"])
