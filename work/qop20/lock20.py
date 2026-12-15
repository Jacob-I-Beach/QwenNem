"""Freeze model-facing data and separate grading keys before any generation."""
from paths20 import *
import cap20,projects20,grade20,length20,random,collections,zipfile,itertools
def build():
    cap20.verify();bank=projects20.bank();order=projects20.order()
    assert len(bank)==len(order)==48 and set(bank)==set(order)
    assert all(len([s for s in bank.values()if s['family']==r['family']])==2 for r in bank.values())
    for i in range(1,25):
        left,right=(bank[f'{i:02d}'+s]for s in 'XY')
        assert left['task']!=right['task'] and left['key']!=right['key']
        assert all('http'not in m and not('models/'in m)for v in (left,right)for m in v['task']['prompts'])
    for k,t in bank.items():
        assert set(t['task'])<={'prompts','files','catalog'}
        for f in t['task']['files']:assert not Path(f).is_absolute()and '..'not in Path(f).parts
    assert sum(1 for p in itertools.permutations('ABCDE',2))==20 and sum(i!='E'for i,j in itertools.permutations('ABCDE',2))==16
    assert [max(n for n in range(1,10)if n*20+5*(n-1)<=span) for span in [94,95]]==[3,4]
    assert 42+8==50 and 19+8==27 and 100*(9+15)//30==80
    caps=cap20.items()
    rng=random.Random(14267);idx=list(range(len(caps)));rng.shuffle(idx)
    # Balance mode order on the identical item.
    series=[dict(id=caps[j]['id'],mode=m)for i,j in enumerate(idx)for m in (['direct','high']if i%2==0 else ['high','direct'])]
    assert len({t['family']for t in caps})==32
    items={'capability':{v['id']:v['messages']for v in caps},'projects':{k:v['task']for k,v in bank.items()}}
    keys={'capability':{v['id']:{k:x for k,x in v.items()if k!='messages'}for v in caps},'projects':{k:{a:b for a,b in v.items()if a!='task'}for k,v in bank.items()}}
    fingerprints={}
    for k,v in [('inputs',items),('keys',keys),('long',length20.setup())]:
        fingerprints[k]=freeze(SUITE/(k+'.json'),v)
    return freeze(SUITE/'protocol.json',dict(version='1.0.0',source={f:sha(H/f)for f in ['cap20.py','projects20.py','grade20.py','length20.py','lock20.py']},frozen=fingerprints,series=series,order=order,
        tier0='Run grade sentinels, provenance and export checks. Match checkpoint identity, launch flags and observed slot membership. Keep test keys out of requests. Derive timestamps and token counts from server receipts. Separate missing receipts from failed tasks. Verify iteration from an extracted archive.',
        tier1='32 self-contained prompts across eight areas. Temperature zero, seed 84751, no tools. Two efforts, direct and Extra High, interleaved with balanced starting mode. Same 1536 output cap. Extra High budget 896. Score content, format and natural completion separately. Record wall, input, reuse and generation. The finite task budget does not define general intelligence. Run one separate exact cold 131072-token archive plus two cached follow-ups. No inference of two-compaction behavior from this.',
        tier2='48 synthetic cases from 24 whole project pairs. Each gets an isolated Desktop profile, unique project files, matched guide, tools and model. Same session identity for twins across fresh profiles. First block includes one case per family and 12 of each polarity. Second reverses the premise. Keep active slot clearing at case boundaries and observe any cached common prefix. 90 seconds per user turn. Main effort Extra High with 896 thinking and 1536 output tokens. No operator answer or permission click. Stop at a necessary question. Count state effects and actual saved file with private deterministic checks when applicable. Do not issue real messages or modify personal files.',
        serving='Original local SC117 with fixed numerical preload, 963 slots, daily 4096 MiB parking, Q8 KV, 135168 configured positions, 2048 input chunk, MTP1. The research executable observes placement. Verify the installed engine vs instrument on two controls. Require paired unchanged-overlay controls for future weight attribution. Report adaptive runs separately.',
        review='Freeze mechanical signals before execution. Keep the machine pass. Review ambiguous wording and false positives against the original evidence, mark any independent decision, and report both. A factual fragment in an incorrect answer earns no content credit. Stop signals, mode labels and number of tool calls alone earn no quality credit. Score the final outcome, every side effect and the need for the operator separately.',
        gates='This is an exposed development anchor. Nothing on it enters the fit queue, teacher examples, private retrieval or sealed confirmation. Rank by delivered work and paired consistency, with losses visible. A future candidate needs at least three additional deliveries per 32 at comparable costs OR equal delivery with at least 15% less time. No new out-of-scope changes, material regressions or avoidable operator interruptions. Replicate by new families at ordinary placement before independently confirming. This baseline does not qualify a release.',
        agent_label_rule='A focused necessary question is a handoff. A tool permission request or a question only inside an observation is not. A selectable option must be available. Amounts in file and chat must agree. Require actual evidence for current source claims. Do not count repeated variants or modes as additional independent projects.',
        sealed='Tier 3 remains offline. Verify only the digest of its existing closed container. No trial prompt is loaded from it.'))
if __name__=='__main__':print(build())
