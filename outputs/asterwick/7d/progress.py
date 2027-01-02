"""Inspect a saved structured timeline. Strictly read-only. Never runs a tool or model."""
from collections import Counter
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from attention import Checkpoint, advise, execution

PHASES=("model","tool","review","wait","other")
STEPS=set(Checkpoint.__annotations__)


def require(value, why):
    if not value:
        raise ValueError(why)


def parse_state(row):
    require(isinstance(row,dict) and set(row)<=STEPS, "unknown milestone fields")
    values=row.copy()
    for k in ("missing","evidence"):
        labels=row.get(k,[])
        require(type(labels) is list and len(labels)<=128 and
                all(type(x)is str and 0<len(x)<=120 for x in labels),"bad evidence labels")
        values[k]=tuple(sorted(set(labels)))
    require(type(row.get("decision"))is str and len(row["decision"])<=120,"missing decision")
    for k in STEPS-{"decision","missing","evidence"}:
        require(type(row.get(k,False))is bool,"invalid milestone flag")
    return Checkpoint(**values)


def audit(doc):
    require(type(doc)is dict and doc.get("schema")==1,"expected schema 1")
    end=doc.get("elapsed_ms")
    require(type(end)is int and 0<end<=86400000,"invalid duration")
    events=doc.get("events")
    require(type(events)is list and 0<len(events)<=512,"invalid event count")
    edges={0,end}
    for ev in events:
        require(type(ev)is dict and ev.get("phase") in PHASES,"unknown phase")
        a,b=ev.get("begin"),ev.get("end")
        require(type(a)is int and type(b)is int and 0<=a<b<=end,"invalid interval")
        require(not ("milestone" in ev and ev["phase"]!="model"),"only model events have decisions")
        edges.update((a,b))
    spent=Counter()
    ordered=sorted(edges)
    for a,b in zip(ordered,ordered[1:]):
        active={ev["phase"]for ev in events if ev["begin"]<=a and b<=ev["end"]}
        winner=next((k for k in PHASES if k in active),"other")
        spent[winner]+=b-a
    status=[]
    chain=[]
    consecutive=[]
    first=None
    for ev in sorted(events,key=lambda x:x["end"]):
        out=dict(phase=ev["phase"],at=ev["end"])
        if "milestone" in ev:
            step=parse_state(ev["milestone"])
            chain.append(step)
            consecutive.append(step)
            out["decision_change"]=len(chain)>1 and chain[-2].decision!=step.decision
            out["evidence_change"]=len(chain)>1 and chain[-2].evidence!=step.evidence
            out["advice"]=advise(consecutive)
            if out["advice"]=="offer_finish" and first is None:
                first=ev["end"]
        else:
            consecutive.clear()
        if "execution" in ev:
            facts=ev["execution"]
            require(type(facts)is dict and ev["phase"] in ("tool","review","wait"),"bad execution")
            for k in ("sent","unattended","pager_pipe","stop","running"):
                require(type(facts.get(k,False))is bool,"invalid execution flag")
            require(type(facts.get("last_output",""))is str and type(facts.get("quiet_ms",0))is int,
                    "invalid command observation")
            out["operation"]=execution(facts)
        status.append(out)
    return dict(elapsed_ms=end,exclusive_ms=dict(spent),milestones=len(chain),
                first_finish_review_ms=first,remaining_observed_ms=end-first if first else None,
                changed_after_offer=bool(first and any(
                    item["at"]>first and (item.get("advice") not in (None,"offer_finish") or
                                        item["phase"]in ("review","wait","tool"))
                    for item in status)),timeline=status)


def demo():
    base=json.loads((HERE/"progress.json").read_bytes())
    negative=audit(base)
    assert negative["exclusive_ms"]==dict(model=5400,tool=3300,wait=2400,review=900)
    assert negative["changed_after_offer"] and negative["remaining_observed_ms"]==2000
    assert any(e.get("operation")=="possible_pager" for e in negative["timeline"])
    normal=json.loads(json.dumps(base))
    normal["events"][-1]["milestone"]=normal["events"][-2]["milestone"]
    clean=audit(normal)
    assert not clean["changed_after_offer"]
    for k,v in [("evidence",["different-edition"]),("pending_effect",True),
                ("missing",["private_choice"]),("conflict",True),("user_check",True)]:
        t=json.loads(json.dumps(base))
        t["events"][-2]["milestone"][k]=v
        assert audit(t)["first_finish_review_ms"] is None
    interrupted=json.loads(json.dumps(base))
    interrupted["events"].append(dict(phase="tool",begin=8200,end=8400))
    assert audit(interrupted)["first_finish_review_ms"] is None
    return dict(unchanged=clean,changed=negative)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",nargs="?",type=Path,default=HERE/"progress.json")
    args=parser.parse_args()
    if args.file.stat().st_size>1048576:
        parser.error("Use a recording under 1 MiB")
    try:
        print(json.dumps(audit(json.loads(args.file.read_bytes())),indent=2))
    except (ValueError,KeyError,TypeError,RecursionError)as exc:
        parser.error(str(exc))
