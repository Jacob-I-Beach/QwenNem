"""End-to-end host rehearsal using the evidence library, two clients and a real temporary file."""
from contextlib import closing
from pathlib import Path
from dataclasses import replace
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE/"evidence")]
from journal import Journal, wire
from continuity import reject
from cases import survey, NEWS, OWNER, PUBLISHER
from evidence import Graph, Question, Draft, decide, grade, digest


def survey_project():
    old, new = survey()
    q = Question(NEWS, "2016-05-26", (PUBLISHER,))
    graph = Graph(OWNER,(old,))
    prior = decide(q,graph)
    assert str(prior.value)=="78"
    def fields(value):
        return dict(target="sample.txt", desired=str(value)+"%")
    def fact(d,n):
        cit,=d.citations
        return dict(id="news", version=n, fact=str(d.value)+"% of US adult Reddit users",
                    span=f"{cit.key} {cit.place} [{cit.start},{cit.end}) {cit.proof}")
    pointer=graph.compact(q)
    signed=digest(pointer)
    trace=[]
    with tempfile.TemporaryDirectory(prefix="asterwick-editor-") as tmp:
        folder=Path(tmp)
        store=folder/"local.sqlite"
        key=(OWNER,"edition")
        with closing(Journal(store)) as desk:
            v=desk.create(*key,topic="survey",goal="Save the news share by May 26",
                          model="local-a",target="sample.txt",text="78%")
            v=desk.change(*key,v,"source",1,**fact(prior,1))
            v=desk.change(*key,v,"observe",2,revision=1,target="sample.txt",value=None,generation="empty")
            v=desk.change(*key,v,"approve",3,revision=1,grant="original",expires=99,**fields(78))
            v=desk.change(*key,v,"compact",4)
            trace.append("original grant retired")
        # The updated edition is a new receipt. The retained prior version remains available.
        graph=Graph(OWNER,(old,new))
        answer=graph.resume(q,pointer,expected_digest=signed)
        assert str(answer.value)=="70"
        assert grade(answer,Draft(q,"supported","70",answer.citations),truth="70").passed
        assert not grade(answer,Draft(q,"supported","70",prior.citations),truth="70").passed
        earlier=decide(replace(q,as_of="2016-04-30"),graph)
        assert str(earlier.value)=="78"
        with closing(Journal(store)) as desk, closing(Journal(store)) as phone:
            v=desk.change(*key,v,"source",5,**fact(answer,2))
            projection=phone.context(*key,5)
            assert projection["next"]=="revise_target" and projection["desired"] is None
            assert "78%" not in wire(projection)
            reject(phone.change,*key,v,"approve",6,revision=1,grant="wrong",expires=120,**fields(78))
            v=phone.change(*key,v,"revise",7,**fields(70))
            v=phone.change(*key,v,"switch",8,model="local-b")
            v=phone.change(*key,v,"observe",9,revision=2,target="sample.txt",value=None,generation="empty")
            v=phone.change(*key,v,"approve",10,revision=2,grant="new",expires=60,**fields(70))
            options=dict(revision=2,grant="new",generation="empty",**fields(70))
            stale=v
            v=desk.change(*key,v,"dispatch",11,**options)
            assert reject(phone.change,*key,stale,"dispatch",11,**options)=="stale client"
            target=folder/"sample.txt"
            with target.open("xb")as f:
                f.write(b"70%")
            v=desk.change(*key,v,"compact",12)
            trace.extend(["correct value with old citation rejected","fresh decision","one reservation"])
        with closing(Journal(store)) as desk:
            assert desk.context(*key,13)["next"]=="inspect"
            v=desk.change(*key,v,"observe",14,revision=2,target="sample.txt",
                          value=target.read_text("ascii"),generation="saved")
            snap=desk.context(*key,14)
            assert snap["next"]=="observed" and snap["receipt"] is None
            assert target.read_bytes()==b"70%" and snap["checkpoint"]==2
            assert answer.citations[0].proof in snap["sources"]["news"]["span"]
            trace.append("observed after restart, authorship unknown")
    return dict(first=prior.value, revised=answer.value, historical=earlier.value,
                stages=trace, compactions=2,bytes_written=3)
