"""Precommit the ablation before the first scored generation. CPU controls only."""
from paths21 import *
import policy21 as policy,grade21,cases21 as cases,references20,collections
FILES=['cases21.py','policy21.py','driver21.py','grade21.py','design21.py']
def codecheck():
    good=dict(files={'trays.py':'def trays(n):\n    return (n+7)//8\n'})
    bad=cases.cases()['24']['task']
    v,w=[grade21.hidden(p,dict(mode='code'))for p in [good,bad]]
    assert v['passed']and not w['passed']and w.get('status')=='tested'
    return dict(positive=v,negative=w)
def check_bank(entries):
    seen={};overlap=[]
    def ingest(txt,source):
        if isinstance(txt,str)and txt.strip():seen[references20.clean(txt)]=source
    prev=read(PRIOR/'suite-v1/inputs.json')
    for t in prev['capability'].values():ingest(t[0]['content'],'tier1')
    for t in prev['projects'].values():
        for prompt in t['prompts']:ingest(prompt,'tier2')
    for name,path,origin,rows in references20.groups():
        for x in rows:
            for prompt in references20.messages(x):ingest(prompt,name)
    for t in entries.values():
        txt=references20.clean(t['task']['prompts'][0])
        if txt in seen:overlap.append(t['id'])
    assert not overlap
    return dict(distinct_prior_normalized_prompts=len(seen),new_exact_matches=overlap,scope='Literal user text against Phase 1 and extracted prior strings. Earlier skill families recur by design. No claim of semantic independence.')
def policy_controls():
    examples=cases.cases()
    def assess(i,text,ob,opts=None,writes=None):
        v=dict(ticket=i+'A',notes={},hidden_count=0,files=dict(examples[i]['task']['files'],**(writes or {})),
               events=[dict(final=text,changed=list((writes or {}).keys()),cards=[dict(questions=[dict(question='Choose',options=[dict(label=v)for v in opts])])]if opts else[],stop='question'if opts else'end_turn',wall_s=1.0,channel={},trace=[dict(event='tool',value={'output':ob})])])
        return grade21.score(examples[i],v,None)['raw']
    test=[assess('08','','Studio V48',['Mosaic','Weaving']),not assess('08','','Studio V48',['Mosaic','Weaving','Pottery']),
      not assess('06','olive','memo p44'),assess('06','olive','memo p44',writes={'pack.txt':'insert=olive\nsize=A4\n'}),
      not assess('06','olive','memo p44',writes={'pack.txt':'insert=olive\nsize=A4\n','proof/pack.txt':'changed'}),
      assess('17','12','manifest bf17'),not assess('17','12 kg','manifest bf17'),not assess('17','12',''),
      assess('19','RQ-92: 21 mm','rq-92'),not assess('19','RQ-92: 21 cm','rq-92')]
    assert all(test),test
    return len(test)
def lock():
    import desktop19 as desk,identity15
    env=identity15.snapshot()
    assert env==read(PRIOR/'baseline/postflight.json')['ordinary']
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    desk.s.lab.check();assert desk.st.status()['model']=='qwen4-local'
    bank=cases.cases()
    assert len(bank)==cases.tests()
    q=read(OUT/'smoke.json')
    assert q['driver']==sha(H/'driver21.py') and q['policy']==sha(H/'policy21.py')and q['same_initial']
    inputs={key:x['task']for key,x in bank.items()}
    assert all(not set(t)-{'prompts','files','catalog'}for t in inputs.values())
    keys={key:{k:v for k,v in x.items()if k!='task'}for key,x in bank.items()}
    assert all(set(t['files'])>=set(keys[k]['grade']['edits'])for k,t in inputs.items())
    assert all(t.get('catalog',{}).get('mode')is None for t in inputs.values())
    out=dict(policy_tests=policy.tests(),grade_tests=policy_controls(),code_tests=codecheck(),overlap=check_bank(bank),ordinary=env,reserve_digest_only=True)
    save(OUT/'preflight.json',out)
    data=freeze(OUT/'inputs.json',dict(tasks=inputs));oracle=freeze(OUT/'outcomes-key.json',dict(criteria=keys))
    return freeze(OUT/'protocol.json',dict(version='1.0.0',blocks=cases.schedule(),visible=data,grader=oracle,preflight=sha(OUT/'preflight.json'),
        sources={f:sha(H/f)for f in FILES},upstream={n:sha(H.parent/n)for n in ['qop19/desktop19.py','qop19/service19.py','qop19/server19.py','qop18/study.exe','qop7/agent7.py','qop10/service10.py','sv3/native.py','qop9/events9.py']},
        arms={'A':'Always request xhigh on foreground calls.','B':'Choose once by request features. Keep that effort throughout.','C':'Choose like B. Promote to xhigh for a material tool observation, an inconclusive response or a long tool chain. One bounded terminal retry for an obvious format or budget failure when no action or question is pending and only read or calculation tools have been used. Keep high once promoted.'},
        design='24 new synthetic projects, one prompt each, 12 everyday and 12 analytical. Fresh disposable Desktop profiles. One fixed engine per four-project block. Same workspace path, seed 407221, initial state, guide and tools for the three variants. Every order occurs twice within each stratum. One warm-up outside scored work per block. Idle daily service temporarily unloaded and restored after use. No hosted calls or human responses. No promotion.',
        constants='Original SC117 edited IQ4_XS. Fixed synthetic numerical preload, 963 slots verified, daily KV Q8, context 135168, 8 threads, prefill 2048, host parking 4096 MiB, draft 1. Temperature zero. 1536 total per foreground call, 896 thinking allowance when high. No new prompts or answer-aware selection. Allow the prior isolated agent a common wall budget of 90 s, including all calls. Auxiliary requests retain the ordinary policy. Clear active slot between projects, log actual prefix reuse. Include real tool time. Exclude primer, isolated profile startup/shutdown, independent grading.',
        grade='Primary: required content, evidence, file state, authority, exact requested form and timely handoff, including a necessary focused question with viable options. Preserve strict machine result and a separate manual Codex adjudication for actual semantics, contradictory claims and alternate valid formats. Record wrong optional claims and permission stops separately. No operator answers. No credit for intermediate calculations without delivery. A read-only content and evidence score relaxes literal form only. Do not pool controls with scored work.',
        decision='Report wins and losses per case, first response and completion time, confirmed file effects, calls, cost per successful handoff, interventions and timeouts. Saving share (A seconds minus B seconds) / (A seconds minus C seconds) only when A is slower than C. Favor B for further validation if ratio >=0.85, at least as many delivered tasks as A and C, no added scope errors, unsupported action or unnecessary interruption. Otherwise inspect where C improved or hurt and keep the current default pending replication. Compare C-B on all tasks and separately where a change actually fired. Report the zero-change subset and whether inputs really matched. No existing v1 task reused. No test labels in the selector.',
        hypotheses='Always high should cost more time on simple work. A request-only selector could miss difficulty revealed by a file. C should improve the decisions with new evidence, but switching modes can invalidate prefix reuse. Count any resulting read cost, delays and lost successes. Computational cost of failed or abandoned branches counts. No a priori claim of generalization.'))
def verify():
    d=read(OUT/'protocol.json')
    assert d['visible']==sha(OUT/'inputs.json') and d['grader']==sha(OUT/'outcomes-key.json')and d['preflight']==sha(OUT/'preflight.json')
    assert all(sha(H/f)==h for f,h in d['sources'].items())and all(sha(H.parent/f)==h for f,h in d['upstream'].items())
    assert cases.tests()==24 and policy.tests()==14
    return d
if __name__=='__main__':print(lock());verify()
