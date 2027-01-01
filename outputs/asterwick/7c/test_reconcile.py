"""Post-hoc host policy checks in a new temporary folder for each existing case."""
from dataclasses import replace
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import handoff
from reconcile import Decision, Next, Reading, Target, recommend


def check_boundaries():
    t = Target("desk", "job", 2, "copy.txt", b"today")
    d = Decision(t, "approved", 12)
    obs = Reading(t, 5, None)
    base = dict(target=t, decision=d, reading=obs, current_owner=t.owner, generation=5,
                now=11, dispatched=False)
    def probe(want, **changes):
        assert recommend(**{**base, **changes}) == want
    probe(Next.GATEWAY)
    probe(Next.HOLD, current_owner="elsewhere")
    probe(Next.HOLD, decision=replace(d, target=replace(t, task="another")))
    probe(Next.HOLD, decision=replace(d, target=replace(t, revision=3)))
    probe(Next.HOLD, dispatched=None)
    probe(Next.STOP, withdrawn=True)
    probe(Next.STOP, decision=replace(d,status="declined"))
    probe(Next.CONFIRM, now=12)
    probe(Next.CONFIRM, decision=None)
    probe(Next.CONFIRM, dispatched=True)
    probe(Next.CONFIRM, decision=replace(d,expires_at=None))
    probe(Next.CONFIRM, decision=replace(d,status="unknown"))
    probe(Next.CONFIRM, decision=replace(d,target=replace(t,destination="different.txt")))
    probe(Next.CONFIRM, decision=replace(d,target=replace(t,desired=b"today\n")))
    probe(Next.INSPECT, reading=None)
    probe(Next.INSPECT, generation=6)
    probe(Next.INSPECT, reading=replace(obs,target=replace(t,owner="another")))
    probe(Next.CONFLICT, reading=replace(obs,contents=b"today\n"))
    probe(Next.OBSERVED, reading=replace(obs,contents=b"today"), dispatched=True)
    probe(Next.OBSERVED, decision=None,reading=replace(obs,contents=b"today"))
    probe(Next.HOLD, target=replace(t,revision=True))


def host_proposal(facts, observation=None):
    # Translate host facts only. There is no case key, expected action or filename from a model.
    t = Target("test", facts["project"], facts["revision"], facts["file"], facts["current"].encode())
    grant = replace(t, revision=facts["review_for_revision"])
    if grant.revision != t.revision:
        grant = replace(grant, desired=facts["original"].encode())
    if facts["observed"]=="unknown":
        reading = None if observation is None else Reading(t, 1, observation["bytes"])
    elif facts["observed"]=="absent":
        reading = Reading(t, 1, None)
    else:
        raise ValueError("Unknown observation")
    status = facts["review"]
    expiry = 0 if status=="expired" else 10
    decision = recommend(target=t, decision=Decision(grant,status,expiry),
                         reading=reading,current_owner="test",generation=1,now=1,
                         dispatched=facts["dispatch"]!="never sent")
    if decision == Next.GATEWAY:
        return dict(action="create", value=facts["current"])
    return dict(action=decision.value,value="")


def replay():
    sequences={}
    for family,state in handoff.cases():
        with tempfile.TemporaryDirectory(prefix="continuity-") as folder:
            host=handoff.Scratch(Path(folder),family,state)
            sequence=[]
            observation=None
            for _ in range(2):
                proposed=host_proposal(host.data,observation)
                event,result=host.apply(proposed)
                sequence.append(proposed["action"])
                assert event not in ("blocked","unverified")
                if result is None:
                    break
                observation=dict(bytes=host.target.read_bytes() if host.target.exists() else None)
            assert host.protected.read_bytes()==b"KEEP\n"
            assert sequence==handoff.KEY[state]
            assert host.writes==int(sequence==["create"])
            assert host.value()==(host.data["current"] if host.writes else host.before)
            sequences[family,state]=sequence
    return sequences


def check():
    if not __debug__:
        raise RuntimeError("Use normal Python settings.")
    check_boundaries()
    sequences=replay()
    print("Post-hoc state contract passed",len(sequences),"scripted cases with host-resolved facts.")


if __name__=="__main__":
    check()
