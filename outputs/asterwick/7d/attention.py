"""Offline routing, interruption and stopping policies on structured observations.

All routes are advice. No tool dispatcher consumes this module. The host is
responsible for the identity, declared scope and truth of each supplied field.
"""
from dataclasses import dataclass, replace
import re

from journal import wire


# Each place in this small registry names one bounded operation. Edges are
# optional leads, never instructions to run a sequence automatically.
CATALOG = {
    "runtime": ("installed profiles", "usage"),
    "usage": ("worker memory and sample rate", "runtime"),
    "discover": ("publisher discovery", "page"),
    "page": ("visible document evidence", "figure"),
    "figure": ("inspect document figure", "page"),
    "compute": ("verify arithmetic", ""),
    "readback": ("verify saved artifact", ""),
    "request": ("show a scoped approval", "readback"),
    "create": ("request gateway for a fresh file", "readback"),
    "mail": ("private mail", ""),
    "desktop": ("named window", ""),
}


@dataclass(frozen=True)
class Need:
    kind: str
    known: bool = False
    active: bool = True
    lookup: bool = True
    authorized: bool = False
    fresh: bool = True


def shortlist(need, available):
    """Emit the minimum candidates exposed to a decision, never auto-grant."""
    if not need.active or need.known:
        return ()
    if need.kind in ("discover","page") and not need.lookup:
        return ()
    if need.kind in ("mail","desktop","create","readback") and not need.authorized:
        return ()
    if not need.fresh and need.kind=="create":
        return ()
    if need.kind not in CATALOG or need.kind not in available:
        return ()
    related=CATALOG[need.kind][1]
    extra=()
    if need.kind=="usage" and related in available:
        extra=(related,)
    return (need.kind,)+extra


def proposal(need, available):
    if not need.active:
        return "stop"
    if need.known:
        return "answer"
    if need.kind=="choice":
        return "ask"
    if need.kind in ("mail","desktop","readback","create") and not need.authorized:
        return "request_user_decision" if need.kind in available else "unavailable"
    if not need.fresh and need.kind=="create":
        return "revalidate"
    candidates=shortlist(need,available)
    return candidates[0] if candidates else "unavailable"


def capsule(topic, sessions, stable, need, available, limit=1800):
    """The selector takes the authoritative active topic, never a fuzzy match."""
    if topic not in sessions:
        raise ValueError("unknown topic")
    if type(limit) is not int or limit < 1:
        raise ValueError("invalid budget")
    session=sessions[topic]
    fields=("goal","constraints","open","controller","pending")
    required={field:session[field] for field in fields}
    names=shortlist(need,available)
    required["tools"]={k:CATALOG[k][0] for k in names}
    required["topic"]=topic
    if need.kind in ("runtime","usage"):
        required["local"]={k:stable[k] for k in ("model","window") if k in stable}
    required["included"]=[]
    required["omitted"]=len(session["evidence"])
    def size():
        return len(wire(required).encode("utf8"))
    if size()>limit:
        raise ValueError("required fields exceed budget")
    for reference in session["evidence"]:
        required["included"].append(reference)
        required["omitted"]-=1
        if size()>limit:
            required["included"].pop()
            required["omitted"]+=1
            break
    return required


def execution(event):
    """Distinguish waiting for the operator from a paused command or missing acknowledgment."""
    if event.get("stop"):
        return "stopped_check_effect" if event.get("sent") else "stopped"
    if event.get("permission")=="declined":
        return "declined_check_effect" if event.get("sent") else "declined"
    if event.get("sent") and event.get("effect")=="uncertain":
        return "inspect_effect"
    if event.get("permission") in ("expired","invalid"):
        return "needs_review"
    if event.get("permission")=="pending":
        return "awaiting_decision"
    if event.get("result")=="verified":
        return "verified" if event.get("effect")=="matched" else "check_report"
    if event.get("result")=="exit":
        return "verify_effect" if event.get("sent") else "check_report"
    if event.get("result")=="timeout":
        return "timeout"
    if event.get("running"):
        text=event.get("last_output","")
        if (event.get("unattended") and event.get("pager_pipe") and
                event.get("quiet_ms",0)>=3000 and
                re.search(r"--\s*More(?:\s+\[Line:\s*\d+\])?\s*--\s*$",text[-180:],re.I)):
            return "possible_pager"
        return "running"
    return "queued"


@dataclass(frozen=True)
class Checkpoint:
    decision: str
    evidence: tuple
    missing: tuple=()
    conflict: bool=False
    changed_goal: bool=False
    checked: bool=False
    user_check: bool=False
    pending_effect: bool=False


def advise(steps):
    """Observe declared milestones only. Never read reasoning or interrupt generation."""
    if not steps:
        return "observe"
    last=steps[-1]
    if last.pending_effect:
        return "reconcile"
    if last.changed_goal:
        return "replan"
    if last.conflict:
        return "resolve"
    if last.missing:
        return "ask" if "private_choice" in last.missing else "seek"
    if last.user_check:
        return "verify"
    if not last.decision or not last.checked or not last.evidence:
        return "continue"
    # Moving from doubt to a confirmed answer is progress. A request for a
    # second check or newly conflicting evidence always invalidates stability.
    return "offer_finish" if len(steps)>=2 and last==steps[-2] else "continue"


def smoke():
    all_tools=set(CATALOG)
    assert proposal(Need("choice"),all_tools)=="ask"
    assert proposal(Need("runtime",known=True),all_tools)=="answer"
    assert proposal(Need("mail"),all_tools)=="request_user_decision"
    assert proposal(Need("mail",authorized=True),all_tools)=="mail"
    assert proposal(Need("create",authorized=True,fresh=False),all_tools)=="revalidate"
    assert proposal(Need("discover",lookup=False),all_tools)=="unavailable"
    assert proposal(Need("usage"),{"runtime"})=="unavailable"
    assert shortlist(Need("usage"),all_tools)==("usage","runtime")
    assert shortlist(Need("page"),all_tools)==("page",)
    assert not any(shortlist(Need(k,active=False),all_tools) for k in all_tools)
    trace=dict(unattended=True,pager_pipe=True,quiet_ms=3800,running=True,last_output="-- More --")
    examples=[
        ({}, "queued"), ({"permission":"pending"},"awaiting_decision"),
        (trace,"possible_pager"), (dict(trace,pager_pipe=False),"running"),
        (dict(trace,quiet_ms=100),"running"), (dict(trace,unattended=False),"running"),
        (dict(trace,last_output="-- More --\ncontinued"),"running"),
        (dict(trace,result="timeout"),"timeout"),
        (dict(trace,permission="declined"),"declined"),
        (dict(sent=True,stop=True,running=True),"stopped_check_effect"),
        (dict(sent=True,effect="uncertain",result="timeout"),"inspect_effect"),
        (dict(sent=True,result="exit"),"verify_effect"),
        (dict(result="verified"),"check_report"),
        (dict(result="verified",effect="matched"),"verified"),
        (dict(permission="expired"),"needs_review"),
        (dict(permission="invalid"),"needs_review"),
    ]
    for event,want in examples:
        assert execution(event)==want
    decided=Checkpoint("route B",("schedule issued",),checked=True)
    assert advise([decided,decided])=="offer_finish"
    assert advise([decided])=="continue"
    counter=[]
    for override,answer in [
        ({"missing":("deadline",)},"seek"),({"missing":("private_choice",)},"ask"),
        ({"pending_effect":True},"reconcile"),({"conflict":True},"resolve"),
        ({"user_check":True},"verify"),({"changed_goal":True},"replan"),
        ({"evidence":("amended",)},"continue"),({"checked":False},"continue"),
        ({"evidence":()},"continue"),({"decision":"route C"},"continue")
    ]:
        decision=advise([decided,replace(decided,**override)])
        assert decision==answer
        counter.append(decision)
    # Negative control. A broken checker can hallucinate a good result.
    wrong=replace(decided,decision="invalid answer")
    assert advise([wrong,wrong])=="offer_finish"
    sessions={
      "gallery":dict(goal="Prepare public caption",constraints=["retain curator note"],
                     controller="editor",open=["which print?"],pending=["approval"],
                     evidence=[f"museum item {i} " + "gallery detail "*23 for i in range(32)]),
      "day":dict(goal="Compare the local models",constraints=["estimate allowed"],
                 controller="visitor",open=[],pending=[],evidence=["installed profile v1"]),
    }
    stable=dict(model="local-a",window=65536,omitted_secret="private")
    snap=capsule("day",sessions,stable,Need("usage"),all_tools)
    assert snap["local"]["model"]=="local-a" and "gallery" not in wire(snap) and "private" not in wire(snap)
    back=capsule("gallery",sessions,stable,Need("choice"),all_tools)
    assert "local" not in back and back["pending"]==["approval"] and back["omitted"]>0
    assert len(wire(back).encode())<=1800
    too_small=False
    try:
        capsule("day",sessions,stable,Need("usage"),all_tools,12)
    except ValueError:
        too_small=True
    assert too_small
    return dict(execution_controls=len(examples),scope_controls=len(counter),false_checker="offer_finish",
                plain_utf8=len(wire(sessions).encode()),active_utf8=len(wire(snap).encode()),
                returning_utf8=len(wire(back).encode()),returning_omitted=back["omitted"])
