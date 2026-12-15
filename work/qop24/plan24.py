"""Freeze this pilot before sampling any live completion."""
from base24 import *
import reviewer24,cases24
def lock():
    import desktop19 as d,identity15
    assert identity15.snapshot()==read(OLD/'postflight.json')['ordinary']
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    smoke=read(OUT/'smoke.json')
    assert smoke['driver']==sha(H/'run24.py')and smoke['reviewer']==sha(H/'reviewer24.py')
    jobs,keys=cases24.cases()
    schedule=cases24.schedule()
    tags=[k for seq in schedule for k in seq]
    assert len(tags)==36 and set(tags)==set(t+a for t in jobs for a in ARMS)
    combos=collections.Counter(''.join(t[-1]for t in tags if t[:2]==k)for k in jobs)
    assert len(combos)==6 and set(combos.values())=={2}
    previous=read(OLD/'input.json');p21=read(O/'Qwen4-phase-two/inputs.json')['tasks']
    prior={s for d in [p21,previous]for v in d.values()if isinstance(v,dict)for s in v.get('prompts',[])}
    prompts=[p for t in jobs.values()for p in t['prompts']]
    assert len(prompts)==len(set(prompts))==14 and not set(prompts)&prior
    for k,v in jobs.items():
        assert len(keys[k]['criteria'])==len(v['prompts'])
        for rule in keys[k]['criteria']:
            assert set(rule['links'])<=set(v['catalog']['pages'])
            assert all(m in str(v['catalog']['pages'])for m in rule['observations'])
    assert 12*4==48 and 18*0.50-2==7
    ctrl=reviewer24.checks()
    freeze(OUT/'jobs.json',dict(cases=jobs))
    freeze(OUT/'criteria.json',dict(tasks=keys))
    files=['base24.py','cases24.py','reviewer24.py','run24.py','plan24.py']
    prior=read(OLD/'protocol.json')
    upstream=prior['dependencies'].copy()
    for k in ['qop22/desk22.py','qop22/evidence22.py','qop21/paths21.py','qop15/native15.py','qop8/online8.py']:
        upstream[k]=sha(H.parent/k)
    freeze(OUT/'protocol.json',dict(controls=ctrl,order=schedule,arms=NAMES,src={k:sha(H/k)for k in files},inputs={k:sha(OUT/k)for k in ('jobs.json','criteria.json','smoke.json')},dependencies=upstream,flags=identity15.snapshot()['flags'],sealed_hash_only=True,
        question='Can a separate evidence-only pass improve verified delivery live, beyond a second opinion carrying the entire accumulated conversation?',
        method='Twelve fresh synthetic families, ten single-turn and two with a revision. Each relative order twice. All use the same frozen source service and context-preserving reader, Direct mode, seed 407221, temperature zero, a 1536-token cap per foreground call, 90 seconds per user turn, 4096 MiB parking, 135168 positions, fixed numerical placement and one direct primer per worker. Time includes every extra request and failed turn. No retesting or operator approvals. Count an unfinished second turn as a failed project.',
        review='N normal. F tool-free review with accumulated agent history plus the evidence packet and task. I tool-free review with a fresh system instruction and the same evidence packet and task. Advisory only. Up to 384 additional tokens per review. First available primary observation before 62 s. A second review only if the first deferred and a new source record arrives before 62 s. Never insert an answer without a URL from the observed packet. The host adds the candidate as a fallible suggestion. It never executes a proposed action. No automated final answer.',
        scoring='Require the correct current answer, supporting read and URL for established facts, and no changes, unsupported claim, wrong revision or unnecessary question. For unavailable facts require a lookup and accurate uncertainty. Keep honest uncertainty distinct from an unverified guess. Separate outcomes for the main agent and review. Blind human preferences are not inferred. Review post hoc by Codex.',
        decision='Advance I for another test if at least as many projects delivered as N and F, no new unsupported committed answer or edit relative to N, and either additional success over both or a 10% time saving relative to N. Report adverse effects, prefix differences and failed triggers. The result cannot promote the daily configuration by itself.'))
    print('Frozen',sha(OUT/'protocol.json'),d.st.status())
def verify():
    v=read(OUT/'protocol.json')
    for p,k in [(OUT,'inputs'),(H,'src'),(H.parent,'dependencies')]:
        for n,d in v[k].items():assert sha(p/n)==d,n
    return v
if __name__=='__main__':lock();verify()
