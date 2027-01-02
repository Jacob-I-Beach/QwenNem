"""Rehearse a project's state across a restart, changed evidence and a lost reply."""
from contextlib import closing
from pathlib import Path
import tempfile
from journal import Journal, Refused, wire

MAIN = dict(topic="concert",goal="Save the signed hall in dispatch.txt",model="local-a",
            target="dispatch.txt",text="ASH")
OP = dict(revision=2,target="dispatch.txt",desired="IRIS")
READ = dict(revision=2,target="dispatch.txt",generation="empty.v1",value=None)


def reject(fn,*args,**params):
    try:
        fn(*args,**params)
    except Refused as error:
        return str(error)
    raise AssertionError("an invalid replay was accepted")


def demo():
    report=[]
    with tempfile.TemporaryDirectory(prefix="asterwick-replay-") as tmp:
        path=Path(tmp)/"task.db"
        owner,key="operator","hall"
        with closing(Journal(path)) as pc:
            v=pc.create(owner,key,**MAIN)
            v=pc.change(owner,key,v,"source",1,id="dispatch",version=1,span="p1 row 3",fact="ASH")
            v=pc.change(owner,key,v,"ask",2,question="Which edition controls?")
            # A second topic has its own task, evidence and model. No prompt from
            # the first one is handed to it. This is a host projection only.
            other=pc.create(owner,"walk",topic="walk",goal="Pick a time",model="local-b",
                            target="plan.txt",text="16:00")
            other=pc.change(owner,"walk",other,"source",3,id="weather",version=1,
                            span="16:00",fact="Dry")
            side=pc.context(owner,"walk",4)
            assert "ASH" not in wire(side) and "dispatch" not in wire(side)
            assert pc.context(owner,key,4)["next"]=="ask_once"
            report.append(dict(stage="Detour",decision=side["next"],topic=side["topic"]))
            v=pc.change(owner,key,v,"compact",4)
        with closing(Journal(path)) as pc, closing(Journal(path)) as phone:
            assert pc.view(owner,key)[0]==v
            assert pc.context(owner,key,4)["outstanding"]==["Which edition controls?"]
            v=pc.change(owner,key,v,"invalidate",5,id="dispatch")
            snap=pc.context(owner,key,5)
            assert snap["next"]=="refresh_source" and snap["sources"]=={}
            report.append(dict(stage="Edition withdrawn",decision=snap["next"],topic=snap["topic"]))
            v=pc.change(owner,key,v,"source",6,id="dispatch",version=2,span="p3 row 1",fact="IRIS")
            v=pc.change(owner,key,v,"resolve",7,question="Which edition controls?")
            v=pc.change(owner,key,v,"revise",8,target=OP["target"], desired=OP["desired"])
            v=pc.change(owner,key,v,"observe",9,**READ)
            v=pc.change(owner,key,v,"approve",10,**OP,grant="first",expires=90)
            v=pc.change(owner,key,v,"switch",11,model="local-b")
            assert pc.context(owner,key,11)["next"]=="inspect"
            v=pc.change(owner,key,v,"observe",12,**READ)
            assert pc.context(owner,key,12)["next"]=="review"
            reject(pc.change,owner,key,v,"approve",12,**OP,grant="first",expires=60)
            report.append(dict(stage="New worker, old approval",decision="review",topic="concert"))
            v=pc.change(owner,key,v,"approve",13,**OP,grant="new",expires=50)
            w=phone.view(owner,key)[0]
            options={**OP,"grant":"new","generation":"empty.v1"}
            v=pc.change(owner,key,v,"dispatch",14,**options)
            assert reject(phone.change,owner,key,w,"dispatch",14,**options)=="stale client"
            # A separate exclusive file create succeeds. Lose the acknowledgment.
            target=Path(tmp)/"dispatch.txt"
            with target.open("xb") as out:
                out.write(b"IRIS")
            assert pc.context(owner,key,15)["next"]=="inspect"
            v=pc.change(owner,key,v,"compact",16)
            reject(phone.view,"foreign",key)
            reject(pc.change,owner,key,v,"dispatch",17,**options)
            report.append(dict(stage="Lost acknowledgment",decision="inspect",topic="concert"))
        with closing(Journal(path)) as phone:
            v=phone.change(owner,key,v,"observe",18,revision=2,target=target.name,
                           generation="after.v2",value=target.read_text(encoding="utf-8"))
            snap=phone.context(owner,key,18)
            assert snap["checkpoint"]==2 and snap["next"]=="observed"
            assert snap["attempted"] and snap["receipt"] is None
            assert "ASH" not in wire(snap) and "weather" not in wire(snap)
            assert not snap["outstanding"] and snap["sources"]["dispatch"]["span"]=="p3 row 1"
            report.append(dict(stage="Current file matches",decision="observed",topic="concert"))
            # A newer manual change must never be undone just because the old file matched.
            target.write_bytes(b"ELM")
            v=phone.change(owner,key,v,"observe",19,revision=2,target=target.name,
                           generation="manual.v3",value=target.read_text(encoding="utf-8"))
            assert phone.context(owner,key,19)["next"]=="conflict"
            v=phone.change(owner,key,v,"cancel",20)
            v=phone.change(owner,key,v,"receipt",21,revision=2,result="ack")
            assert phone.context(owner,key,21)["next"]=="stopped"
            assert target.read_bytes()==b"ELM"
            report.append(dict(stage="Late acknowledgment after stop",decision="stopped",topic="concert"))
            after=phone.context(owner,key,21)
            assert after["prior_unverified"]["value"]=="ELM" and after["reconciliation_due"]
            reject(phone.change,owner,key,v,"delete",22)
            # Separately granted host audit of a retired task. Never auto-read a stopped project.
            v=phone.change(owner,key,v,"observe",22,revision=2,target=target.name,
                           value=target.read_text(encoding="utf-8"),generation="manual.v3")
            assert phone.context(owner,key,22)["next"]=="stopped"
            phone.change(owner,key,v,"delete",22)
            reject(phone.view,owner,key)
            assert phone.db.execute("SELECT COUNT(*) FROM events WHERE task_id=?",(v[0],)).fetchone()==(0,)
            new=phone.create(owner,key,**MAIN)
            assert new[0]!=v[0]
            reject(phone.change,owner,key,(v[0],0),"cancel",23)
            assert phone.context(owner,"walk",23)==side
    return report


def matrix():
    """Shared cases stress distinct transitions, not independent project scores."""
    from itertools import product
    rows=[]
    with closing(Journal(":memory:")) as store:
        for idx,(applied,channel,change,stop,device) in enumerate(product(
                ("none","matches","changed"),("yes","expired","invalid","declined","not_reviewed","sent"),
                ("same","switch","compact","invalidated"),(False,True),("pc","phone","other"))):
            owner,key="home",str(idx)
            v=store.create(owner,key,**MAIN)
            def do(kind,now,**args):
                nonlocal v
                v=store.change(owner,key,v,kind,now,**args)
            op=dict(revision=1,target="dispatch.txt",desired="ASH")
            do("source",1,id="edition",version=1,span="3",fact="ASH")
            do("observe",2,revision=1,target="dispatch.txt",generation="r0",value=None)
            if channel in ("yes","expired","sent"):
                do("approve",3,**op,grant="g",expires=4 if channel=="expired" else 100)
            if channel=="sent":
                do("dispatch",4,**op,grant="g",generation="r0")
            if channel=="invalid":
                do("review_failed",4,revision=1,reason="invalid")
            if change=="switch":do("switch",5,model="local-b")
            elif change=="compact":do("compact",5)
            elif change=="invalidated":do("invalidate",5,id="edition")
            if applied!="none":
                do("observe",6,revision=1,target="dispatch.txt",generation="r1",
                   value="ASH" if applied=="matches" else "ASH\n")
            if channel=="declined":do("decline",7)
            if stop:do("cancel",8)
            # This oracle reads the independent case design and never the model or journal's decision.
            expected=(channel=="yes" and device!="other" and change=="same" and applied=="none" and not stop)
            try:
                store.change("home" if device!="other" else "away",key,v,"dispatch",9,
                             **op,grant="g",generation="r0")
                accepted=True
            except Refused:
                accepted=False
            assert expected==accepted,(idx,channel,change,applied,stop,device)
            rows.append(accepted)
    return dict(transitions=len(rows),accepted=sum(rows),refused=rows.count(False))
