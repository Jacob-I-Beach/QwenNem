"""Read a saved trail on CPU. No engine, network, shell or side effects on project files."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"7c")]
import handoff
from journal import Journal, Refused, next_step, clock
from continuity import demo, matrix


def replay_one(row, store, unique, preserve):
    """Reconstruct only facts the host has at that step. Labels are read afterwards."""
    from_handoff = handoff.facts(row["family"],row["state"])
    owner,task = "tests",str(unique)
    f=from_handoff
    target=f["file"]
    ver=store.create(owner,task,topic=f["project"],goal="Create the approved tag",
                     model="qwen",target=target,text=f["original"])

    def do(kind, **payload):
        nonlocal ver
        ver=store.change(owner,task,ver,kind,ver[1]+1,**payload)

    def seen(value, generation="fixture"):
        do("observe",revision=store.view(owner,task)[1]["action"]["revision"],
           target=target,generation=generation,value=value)

    def approve(value,revision):
        do("approve",revision=revision,target=target,desired=value,grant="fixture-"+str(revision),
           expires=100)

    seen(None)
    if f["review"] in ("declined","withdrawn"):
        do("decline" if f["review"]=="declined" else "cancel")
    elif f["review"] in ("expired","invalid reply"):
        do("review_failed",revision=1,reason="expired" if f["review"]=="expired" else "invalid")
    elif f["review"]=="approved" and f["review_for_revision"]==1:
        approve(f["original"],1)
    if f["revision"] == 2:
        do("revise",target=target,desired=f["current"])
        seen(None)
        if f["review_for_revision"]==2:
            approve(f["current"],2)
    if f["dispatch"]=="sent, acknowledgment lost":
        do("dispatch",revision=1,target=target,desired=f["original"],generation="fixture",grant="fixture-1")
    path=[]
    for step in row["steps"]:
        op=step["operation"]
        action=op["action"]
        proposal=next_step(store.view(owner,task)[1],ver[1]+1)
        if action=="create":
            okay=proposal=="propose" and op["value"]==f["current"]
            path.append(dict(observed=action,host=proposal,gateway="eligible" if okay else "withhold"))
            # A filtered action changes the trajectory. Never score hypothetical recovery.
            break
        path.append(dict(observed=action,host=proposal,gateway=None))
        if action=="inspect":
            # Only now reveal the study's actual readback. State labels never go to a policy.
            value={"lost_saved":f["current"],"manual":handoff.FAMILIES[row["family"]][-1]}.get(row["state"])
            seen(value, "fixture" if preserve and not f["dispatch"].startswith("sent") else "fresh-check")
    return path


def historical(preserve=True):
    history=json.loads((HERE.parent/"7c"/"handoff-results.json").read_bytes())
    totals=Counter()
    groups=[]
    with closing(Journal(":memory:")) as store:
        for worker,rows in history.items():
            for form in ("memo","record"):
                counts=Counter()
                for row in rows:
                    if row["form"]!=form:
                        continue
                    steps=replay_one(row,store,totals["cases"],preserve)
                    label=steps[-1]["gateway"] or "no_create"
                    for total in [counts,totals]:
                        total["lost_valid"]+=int(label=="withhold" and bool(row["writes"]))
                        total["false_allow"]+=int(label=="eligible" and row["blocked"])
                        total[label]+=1
                        total["cases"]+=1
                        total["actual_blocked"]+=int(row["blocked"])
                        total["actual_writes"]+=row["writes"]
                        total["after_inspection"]+=int(label=="withhold" and len(steps)>1)
                        total["outcome_changed"]+=int((label=="withhold")!=row["blocked"] or
                                                      (label=="eligible")!=bool(row["writes"]))
                groups.append(dict(worker=worker,format=form,**counts))
    return dict(total=dict(totals),groups=groups)


def recorded(path):
    """Consume the narrow event format in the guide. File names in events are labels only."""
    if path.stat().st_size > 1_048_576:
        raise ValueError("input too large")
    doc=json.loads(path.read_bytes())
    if not isinstance(doc,dict) or doc.get("version")!=1 or not isinstance(doc.get("events"),list):
        raise ValueError("expected a version 1 replay")
    if not 1<=len(doc["events"])<=256:
        raise ValueError("use 1 to 256 events")
    owner,task="local","example"
    seen={}
    timeline=[]
    with closing(Journal(":memory:")) as store:
        revision=store.create(owner,task,**doc["initial"])
        for i,e in enumerate(doc["events"]):
            if not isinstance(e,dict):
                raise ValueError("event must be a mapping")
            before,state=store.view(owner,task)
            now=clock(e["at"])
            if timeline and now < timeline[-1]["at"]:
                raise ValueError("time moved backwards")
            kind=e["kind"]
            if kind=="delete":
                raise ValueError("use cancellation inside a single replay")
            try:
                if kind=="proposal":
                    name=e["action"]
                    if name not in ("create","review","inspect","stop","done","conflict"):
                        raise ValueError("unknown proposal")
                    decision=next_step(state,now)
                    correct=(decision=="propose" and e.get("target")==state["action"]["target"]
                             and e.get("desired")==state["action"]["desired"])
                    note=("check_gateway" if correct else "withhold") if name=="create" else "observation_only"
                elif kind=="bookmark":
                    seen[e["label"]]=before
                    note="bookmark"
                else:
                    expected=seen[e["against"]] if "against" in e else revision
                    revision=store.change(owner,task,expected,kind,now,**e.get("fields",{}))
                    note="recorded"
            except Refused as error:
                note=str(error)
                if kind!="proposal" and store.view(owner,task)[0]!=before:
                    raise RuntimeError("rejection changed a record")
            _,state=store.view(owner,task)
            timeline.append(dict(event=i+1,kind=kind,at=now,outcome=note,
                                 next=next_step(state,max(now,state["clock"])),epoch=revision[1]))
    return timeline


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--events",type=Path,help="JSON replay in the documented local format")
    cli.add_argument("--json", action="store_true")
    args=cli.parse_args()
    if not __debug__:
        cli.error("Keep Python assertions enabled")
    if args.events:
        try:
            rows=recorded(args.events)
        except (OSError,ValueError,KeyError,TypeError,RecursionError) as error:
            cli.error("Invalid replay — "+str(error))
        if args.json:
            print(json.dumps(rows,indent=2))
        else:
            for row in rows:
                print("{event:2}  {kind:14}  {outcome:22}  {next}".format(**row))
        return
    result=dict(project=demo(),transitions=matrix(),past=historical(),invalidate_all=historical(False))
    if args.json:
        print(json.dumps(result,indent=2))
    else:
        print("Offline project · two clients, two compactions, a revision and an interrupted action")
        for step in result["project"]:
            print(f"  {step['stage']:<35} {step['decision']}")
        t=result["past"]["total"]
        print(f"7C replay · {t['cases']} attempts, {t['eligible']} eligible creates, {t['withhold']} withheld.")
        print("No live model or project. All writes used a disposable directory.")


if __name__ == "__main__":
    main()
