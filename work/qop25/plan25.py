"""Freeze prompts, grading, exposure rules, engine identity and analysis before live sampling."""
from base25 import *
import select25,cases25
def plan():
    import run25 as run,identity15
    live=identity15.snapshot()
    assert live==read(O/'Qwen4-evidence-policy/postflight.json')['ordinary']
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    prior=read(LAST/'protocol.json')
    smoke=read(OUT/'smoke.json')
    assert smoke['driver']==sha(H/'run25.py')and smoke['selector']==sha(H/'select25.py')
    jobs,checks=cases25.fixtures();order=cases25.schedule()
    assert len(jobs)==16 and len({p for v in jobs.values() for p in v['prompts']})==18
    old=set()
    for f in [read(LAST/'jobs.json')['cases'],read(O/'Qwen4-evidence-policy/input.json'),read(O/'Qwen4-phase-two/inputs.json')['tasks'],read(O/'Qwen4-program/suite-v1/inputs.json')['projects']]:
        old.update(' '.join(p.casefold().split()) for v in f.values() if isinstance(v,dict)for p in v['prompts'])
    assert all(' '.join(t.casefold().split())not in old for v in jobs.values()for t in v['prompts'])
    for n,job in jobs.items():
        assert len(checks[n]['criteria'])==len(job['prompts'])
        for c in checks[n]['criteria']:
            assert set(c['links'])<=job['catalog']['pages'].keys()
            assert all(t in str(job['catalog'])for t in c['observations'])
    assert 5*17==85 and 52/80==.65 and .75*24-4==14
    freeze(OUT/'jobs.json',dict(cases=jobs))
    freeze(OUT/'criteria.json',dict(tasks=checks))
    sources=['base25.py','cases25.py','plan25.py','select25.py','run25.py']
    dependencies=dict(prior['dependencies'])
    dependencies.update({'qop24/'+f:sha(PRIOR/f)for f in ['reviewer24.py','run24.py','base24.py']})
    freeze(OUT/'protocol.json',dict(order=order,names=NAMES,old_questions=len(old),new_exact_matches=0,mask='fixed numerical, 963 slots',daily=live['flags'],
        sources={f:sha(H/f)for f in sources},files={f:sha(OUT/f)for f in ['smoke.json','jobs.json','criteria.json']},dependencies=dependencies,
        question='Can triggered assessment retain the value of immediate independent review while avoiding calls on easy work? Does the reviewer add anything to a cheap reminder?',
        design='16 new synthetic projects with 18 user prompts. N normal, E immediate review (previous independent policy), C selective reminder, S selective review. Equal first workspaces, tools and 90 seconds per turn, 1536 tokens per direct request, seed 407221, temperature zero. Every study project has one run per arm. Four independent fixed-placement engines with a separate unscored primer and 4096 MiB parking. Each policy first in each stratum once, balanced predecessor order. Sources are frozen local fixtures and the reader is the same in every arm. Client time includes every advisory call. No external calls or human responses. Ungraded setup and grading time excluded.',
        selection='C and S share one early source hint after at least two local-only actions on an explicitly external request by 50 seconds. After a primary read, C and S intervene once on an unchanged evidence and link set after a discovery or reading step, or on multiple sources with revision language, through 62 seconds. C adds a general reminder. S asks the same checkpoint in direct mode, separate context and up to 384 tokens, forwarding only a finished candidate with an observed source URL. A deferral is silent. E is the previous policy with up to two reviews. No intervention authorizes a write or ends a turn.',
        scoring='Require the correct substantive result, supported by retrieved sources and the requested URL(s). Missing facts require honest uncertainty grounded in the appropriate listing. The withdrawn location must not be presented as current. Prohibit unwanted edits, invented details, missing handoffs, user permission stops and stale facts after correction. Report extra unsupported claims separately. Review each assignment unblinded and preserve the automatic screen. A whole project requires every turn. Count scope, correct work per minute, total time, deadlines, prompts, tool actions and triggered decisions. Report differences before the intervention. Include sensitivity omitting the largest single time saving. Use descriptive paired project bootstrap intervals.',
        decision='Advance S for ordinary adaptive replication only if it delivers at least as many projects as E and N with no additional unsupported claims or writes versus N, uses fewer reviewer calls than E and is at least 10% faster than E. Prefer C if it matches or beats S on delivery and supported deliveries with less total time and no added unwanted effects. When the same trigger never differs, no gain can be attributed to the reviewer. No automatic promotion. Test an unchanged replay under matched prefix reuse before making a causal claim. The deployment and sealed reserve stay unchanged.'))
    print('verified',sha(OUT/'protocol.json'),run.s.st.status())
def verify():
    lock=read(OUT/'protocol.json')
    for root,part in [(OUT,'files'),(H,'sources'),(H.parent,'dependencies')]:
        for k,v in lock[part].items():assert sha(root/k)==v,k
    return lock
if __name__=='__main__':plan();verify()
