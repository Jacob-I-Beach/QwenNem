"""Verify a local results folder or extracted research kit with Python 3.10+. Requires no model or network."""
from pathlib import Path
import hashlib,math,json,sys,collections,itertools
def digest(v):return hashlib.sha256(v).hexdigest()
def audit(root):
    if not __debug__:raise RuntimeError('Use regular Python so assertions run.')
    root=Path(root).resolve(strict=True)
    load=lambda p:json.loads((root/p).read_bytes())
    filehash=lambda p:digest((root/p).read_bytes())
    hashes=(root/'SHA256SUMS').read_text('utf8').splitlines()
    for line in hashes:
        sha,name=line.split('  ',1)
        assert (root/name).resolve().is_relative_to(root) and filehash(name)==sha, name
    p=load('protocol.json');main=load('results.json')
    assert [filehash(n)for n in ('inputs.json','outcomes-key.json','preflight.json')]==[p[n]for n in ('visible','grader','preflight')]
    assert filehash('explorer.html')==load('ui-check.json')['sha256']
    assert load('ui-check.json')['verified']and load('ui-check.json')['remote_requests']==0
    tasks=load('inputs.json')['tasks'];scope=load('scope/protocol.json');progress=load('progress/protocol.json')
    assert len(tasks)==24 and len(p['blocks'])==6
    assert scope['primary']==progress['upstream']==filehash('protocol.json')
    for z in [p,scope,progress]:
        for name,v in z['sources'].items():assert filehash('source/'+name)==v,name
    for g in [range(1,13),range(13,25)]:
        order=collections.Counter(''.join(t[-1]for b in p['blocks'] for t in b if t[:2]==f'{n:02d}')for n in g)
        assert set(order)==set(map(''.join,itertools.permutations('ABC')))and set(order.values())=={2}
    mask=set();tot=collections.Counter();calls=collections.Counter();markers=0
    def check(block,order,primer,inputs,scores,name):
        nonlocal markers
        assert block['tags']==order and set(order)==set(block['data'])
        c=block['config']
        assert c['engine']==p['upstream']['qop18/study.exe'] and c['ctx']==135168 and c['kv']=='q8' and c['slots']==963 and c['mtp']==1 and c['cache_ram']==4096
        assert c['policy']['frozen'] and c['policy']['profile']=='numerical'
        assert c['flags_checked']==load('preflight.json')['ordinary']['flags']
        seen=[]
        for i,t in enumerate(order):
            v=block['data'][t];e,=v['events'];cs=e['calls']
            assert v['live'] and not v['game'] and not v['errors'] and v['ticket']==t
            assert cs and len(cs)==e['engine_events']
            seen.extend(x['engine']for x in cs)
            if i<primer:
                markers+=1
                continue
            q=t[:2];a=t[-1];w=scores['rows'][t]
            assert v['initial']=={f:digest(b.encode())for f,b in inputs[q]['files'].items()}
            assert t==w['tag']and a==w['arm'] and q==w['case'] and e['stop']==w['stop']
            assert w['n']==len(cs) and e['wall_s']==w['wall']and e['changed']==w['changed']
            assert e['final'].strip()==w['answer'].strip()and e['cards']==w['cards']
            assert w['file_delta']=={k:v['files'].get(k)for k in e['changed']}
            assert w['generated']==sum(x['engine']['completion_tokens']for x in cs)
            assert math.isclose(w['read']*1000,sum(x['engine']['prefill_ms']for x in cs),abs_tol=1e-5)
            assert w['tool_n']==sum(x['event']=='call'for x in e['trace'])
            if w['accepted']:
                assert w['stop'] in ('end_turn','question') and w['wall']<=90.25
                assert w.get('scope',True) and not v['notes'] and not v['hidden_count']
            if name=='main':
                assert w['raw']==machine['rows'][t]['raw']and w['review_content']>=w['accepted']
                assert w['supported']==(w['accepted'] and not w['claim_error'])
                assert w['escalated']==any(x['routing']['escalated']for x in e['views'])
                assert not w['escalated']or a=='C'
                assert cs[0]['sha256']==w['input_bytes']
                if a=='A':assert all(x['effort']=='xhigh'for x in cs if x['phase']!='auxiliary')
                if a=='B':assert all(x['effort']==w['opening']for x in cs if x['phase']!='auxiliary')
                assert all(x['routing']['preset']==a for x in e['views'])
            else:
                assert all(x['effort']=='none'for x in cs if x['phase']=='ordinary')
                if name=='scope':assert all(x['scope_rule']==(a=='Y')for x in e['views'])
            tot[name]+=1;calls[name]+=len(cs)
        assert seen==block['usage'] and len(seen)==len(block['records'])
        for record in block['records']:
            assert record['before']['swaps']==record['after']['swaps']
            for step in ['before','prefilled','after']:
                x=record[step];assert x['n']==963;mask.add((x['hash'],x['mask']))
    machine=load('machine.json')
    for i in range(6):
        check(load('block-'+str(i)+'.json'),[f'{91+i}A']+p['blocks'][i],1,tasks,main,'main')
    for name,z in [('progress',progress),('scope',scope)]:
        scores=load(name+'/results.json');check(load(name+'/data.json'),z['order'],2,z['tasks'],scores,name)
        assert len(scores['rows'])==12
        for a,v in scores['summary'].items():
            rr=[q for q in scores['rows'].values()if q['arm']==a]
            assert len(rr)==6 and sum(q['accepted']for q in rr)==v.get('complete',v.get('accepted'))
            assert math.isclose(sum(q['wall']for q in rr),v.get('time',v.get('wall')))
    rp,rb,rr=load('scope/replay-plan.json'),load('scope/replay-data.json'),load('scope/replay-results.json')
    assert rp['scope']==filehash('scope/protocol.json') and rp['source']==filehash('source/replay21.py')
    assert rp['tasks']['51']==tasks['19'] and set(rr)==set(rp['order'][2:])
    assert rb['tags']==rp['order'] and rb['config']['cache_ram']==4096 and rb['config']['policy']['frozen']
    assert [c['engine'] for t in rb['tags'] for c in rb['data'][t]['events'][0]['calls']]==rb['usage']
    assert len(rb['usage'])==len(rb['records'])
    for rec in rb['records']:
        for step in ['before','after','prefilled']:mask.add((rec[step]['hash'],rec[step]['mask']))
    for t,row in rr.items():
        g=rb['data'][t];e,=g['events']
        assert g['initial']=={f:digest(v.encode()) for f,v in rp['tasks'][t[:2]]['files'].items()}
        assert e['final']==row['answer'] and row['changed']==e['changed'] and e['wall_s']==row['wall']
        assert all(v['scope_rule']==(t[-1]=='Y')for v in e['views'])
    assert len(mask)==1 and markers==10 and tot=={'main':72,'progress':12,'scope':12}
    R=main['rows']
    assert len(R)==72 and calls['main']==main['requests']
    for k in tasks:
        a,b,c=[R[k+h]for h in 'ABC'];u=main['matches'][k]
        assert u['files'] and u['placement'] and u['schema']
        assert u['same_bc']==(b['input_bytes']==c['input_bytes'])
        assert u['initial_match']==(a['registered']==b['registered']==c['registered'])
        assert b['opening']==c['opening']
    scores={}
    for a,v in main['metrics']['all'].items():
        rr=[r for r in R.values()if r['arm']==a]
        assert len(rr)==24 and sum(q['accepted']for q in rr)==v['complete']
        assert math.isclose(sum(q['wall']for q in rr),v['wall'])
        assert sum(q['supported']for q in rr)==v['claims']
        for k in ['tool_n','deadline','generated','raw','n','escalated','retry','asked','scope']:
            assert sum(q[k]for q in rr)==v[k]
        scores[a]=[v['complete'],round(v['wall'],3)]
    a,b,c=[main['metrics']['all'][k]['wall']for k in 'ABC']
    assert main['seconds']['all']['share']==((a-b)/(a-c)if a>c else None)
    u=load('postflight.json')
    assert u['unchanged'] and u['closed_archive_matches']and u['live_study_processes']==0 and u['ordinary']==load('preflight.json')['ordinary']
    assert set(u['original_profile_restored'])=={'main','followup','scope','replay'}
    return dict(files_checked=len(hashes),families=24,assignments=dict(tot),scored_requests=dict(calls),primers=markers+2,regression_replays=4,expert_masks=len(mask),results=scores)
if __name__=='__main__':print(audit(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
