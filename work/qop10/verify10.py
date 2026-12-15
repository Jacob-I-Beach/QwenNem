"""Run offline from the checkout or an extracted kit. Checks records without executing student code."""
from base10 import *
import analysis10,judge10,tasks10,teaching10,review10,ballot10,dispute10
def verify():
    if not __debug__:raise ValueError('Run with assertions enabled.')
    if (ROOT/'hashes.json').is_file():
        hashes=read(ROOT/'hashes.json');assert all(sha(ROOT/k)==v for k,v in hashes.items())
        print(len(hashes),'file digests verified')
    design=read(OUT/'design.json');plan=read(OUT/'protocol.json')
    assert all(sha(H/n)==s for n,s in design['scripts'].items())
    assert all(sha(ROOT/n)==s for n,s in design['support'].items())
    assert sha(OUT/'design.json')==plan['design']and plan['judge']==sha(H/'judge10.py')and plan['tasks_script']==sha(H/'tasks10.py')
    cap=read(OUT/'capture.json');assert cap['script']==sha(H/'capture10.py')and cap['protocol']==sha(OUT/'protocol.json')
    assert plan['order']==tasks10.ORDER and plan['tasks']==tasks10.TASKS and enc(plan['cost'])==enc(tasks10.plan())and plan['code_cases']==judge10.cases()
    records=read(OUT/'sessions.json');hidden=read(OUT/'hidden.json')
    rows,counts=analysis10.summary(records,hidden)
    assert rows==read(OUT/'grades.json')and counts==read(OUT/'results.json')
    assert len(rows)==28 and all(v['identical']for v in counts['repeat'])
    assert review10.review()==read(OUT/'review.json')
    assert teaching10.build()==(read(OUT/'teacher-states.json'),read(OUT/'teacher-key.json'))
    for pos,check in hidden.items():
        if check.get('passed'):assert len(check['cases'])==len(plan['code_cases'][pos[:2]])and all(z['passed']for z in check['cases'])
    controls=read(OUT/'checker-controls.json')
    assert controls['script']==sha(H/'hidden10.py')and all(z['observed']==z['expected']for z in controls['cases'])
    mapping=read(OUT/'ballot-key.json')
    html,meta=ballot10.render(rows,mapping['seed'])
    assert mapping==meta and (OUT/'human-review.html').read_bytes()==html.encode()
    fp=read(OUT/'follow-v2-design.json')
    assert fp['prior']==sha(OUT/'follow-design.json') and sha(H/'followv2.py')==fp['script']
    assert sha(H/'filtered10.py')==fp['filter']and sha(H/'trialqa10.py')==fp['fixture']
    follow=read(OUT/'follow-results.json')
    assert all(q['summary']['effects']and q['summary']['hidden_checks']['passed']for q in follow.values())
    assert len(follow)==3 and all(z['summary']['terminal']!='end_turn'for z in follow.values())
    probes=read(OUT/'dispute-protocol.json');scores=read(OUT/'dispute-results.json')
    assert probes['prior']==sha(OUT/'dispute-design.json') and probes['script']==sha(H/'probe10.py')
    assert read(OUT/'dispute-design.json')['script']==sha(H/'dispute10.py')
    for key,obs in zip(probes['order'],scores['rows'],strict=True):
        q=probes['items'][key]
        assert q['payload']==obs['usage']['sha256']==digest(json.dumps(q['q'],ensure_ascii=False,separators=(',',':')).encode())
        assert key==obs['key']and obs['ok']==(q['target']==obs['decision']and obs['usage']['finish']=='stop')
    for a in 'CE':
        assert sum(r['ok']for r in scores['rows']if r['key'].endswith(a))==scores['summary'][a]['correct']
    usage=read(OUT/'usage.json')
    seq=[z['engine']for key in plan['order']for z in records[key]['events'][0]['calls']]
    seq2=[z['engine']for key in fp['sequence']for z in follow[key]['receipt']['events'][0]['calls']]
    assert len(seq)==usage['calls_primary_and_repeats']and len(seq2)==usage['calls_followup']
    assert digest(enc(seq+seq2+usage['last']))==usage['hash'] and len(seq+seq2+usage['last'])==usage['count']==112
    for obs,line in zip(scores['rows'],usage['last'],strict=True):
        assert all(line[k]==obs['usage']['usage'][k]for k in ('prompt_tokens','completion_tokens'))
    new=read(OUT/'feedback-installed.json');qa=read(OUT/'installed-check.json')
    assert qa['native_tool_ok']and qa['manifest']==new['guide']and new['previous_manifest']==fp['manifest']
    assert new['script']==sha(H/'trial10.py')
    assert new['test']['review']==dispute10.HINT and not new['test']['cases'][0]['passed']
    assert read(OUT/'installed-scope.json')==read(OUT/'stage-scope.json')
    final=read(OUT/'installed-intent.json')
    assert final['manifest']==new['guide'] and final['controls']==read(OUT/'stage-intent.json')['controls']
    assert final['controls']['93']['changed']==['paired.py']and all(v['denied'] and not v['changed']for k,v in final['controls'].items()if k!='93')
    print('Verified 24 primary sessions, 4 repeated controls, 3 development retries, 12 decision calls, 112 total inference records, 6 preference pairs, 15 teaching states and the trial checks.')
if __name__=='__main__':verify()
