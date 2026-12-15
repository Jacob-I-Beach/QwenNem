"""Offline consistency and ledger audit for the released live-assessment subset."""
from pathlib import Path
import json,hashlib,itertools,collections,statistics,math,sys
def sha(b):return hashlib.sha256(b).hexdigest()
def same(x,y):return math.isclose(x,y,abs_tol=.0001)
def audit(folder):
    if not __debug__:raise ValueError('Checks require assertions on.')
    p=Path(folder).resolve()
    get=lambda s:json.loads((p/s).read_bytes())
    digest=lambda s:sha((p/s).read_bytes())
    checks=(p/'SHA256SUMS').read_text(encoding='utf8').splitlines()
    for line in checks:
        h,f=line.split('  ',1)
        assert(p/f).resolve().is_relative_to(p)and digest(f)==h,f
    lock=get('protocol.json');jobs=get('jobs.json')['cases'];key=get('criteria.json')['tasks']
    results=get('results.json');z=results['rows']
    for k,h in lock['inputs'].items():assert digest(k)==h
    for k,h in lock['src'].items():assert digest('source/'+k)==h
    assert set(jobs)==set(key)and len(jobs)==12 and len(z)==36
    assert set(collections.Counter(''.join(t[2]for group in lock['order']for t in group if t[:2]==k)for k in jobs).values())=={2}
    assert len({t[0:2]for seq in lock['order']for t in seq})==12
    masks=set();paid=0;turns=0
    def reconcile(b,tags):
        assert b['tags']==tags and set(b['data'])==set(tags)
        cfg=b['config']
        assert cfg['cache_ram']==4096 and cfg['ctx']==135168 and cfg['kv']=='q8' and cfg['slots']==963 and cfg['policy']['frozen']
        assert cfg['engine']==lock['dependencies']['qop18/study.exe']
        seq=[]
        for tag in tags:
            x=b['data'][tag]
            assert x['ticket']==tag and x['live']and not x['errors']and not x['game']
            for e in x['events']:
                assert len(e['calls'])==e['engine_events']
                seq.extend(c['engine']for c in e['calls'])
        assert seq==b['usage'] and len(seq)==len(b['records'])
        for r in b['records']:
            for phase in ['before','prefilled','after']:
                assert int(r[phase]['mask'],16).bit_count()==963
                masks.add((r[phase]['hash'],r[phase]['mask']))
        return len(seq)
    for i,order in enumerate(lock['order']):
        b=get(f'block-{i}.json')
        paid+=reconcile(b,[str(91+i)+'N']+order)
        for tag in order:
            x=b['data'][tag];a=z[tag]
            events=x['events'];turns+=len(events)
            assert len(events)==len(a['turns'])<=len(jobs[tag[:2]]['prompts'])
            assert not x['hidden_count']and not x['notes']
            assert a['delivered']==(len(events)==len(jobs[tag[:2]]['prompts'])and all(t['correct']for t in a['turns']))
            assert a['supported']==(a['delivered']and not a['unsupported'])
            assert same(sum(e['wall_s']for e in events),a['wall'])
            cs=[c for e in events for c in e['calls']]
            assert len(cs)==a['requests']and sum(c['phase']=='review'for c in cs)==a['review_calls']
            assert not(tag.endswith('N')and a['review_calls'])
            assert a['tokens']==sum(c['engine']['completion_tokens']for c in cs)
            for j,(e,t)in enumerate(zip(events,a['turns'])):
                assert e['final']==t['reply']and t['stop']==e['stop']and not e['changed']
                if t['correct']:assert e['stop']=='end_turn'and t['observed']and t['links']
                assert t['user']==jobs[tag[:2]]['prompts'][j]
                assert [q['probe']for q in e['views']if q.get('probe')]==t['probes']
                assert len(t['probes'])<=2
    for arm,x in results['summary']['all'].items():
        rows=[v for t,v in z.items()if t.endswith(arm)]
        assert len(rows)==12
        for m in ['tools','requests','delivered','tokens','review_calls','wall','permission','supported','deadline','advice']:
            assert same(sum(y[m]for y in rows),x[m]),m
    for k in jobs:assert len({z[k+t]['first_body']for t in 'NFI'})==1
    f=get('forks/design-v2.json')
    assert digest('source/fork24.py')==f['source'] and digest('protocol.json')==f['main']
    fork=get('forks/data.json')
    updates=get('forks/decisions.json')
    count=reconcile(fork,['99N']+f['order']);assert len(masks)==1
    assert len(updates)==6
    for w in updates:
        turns_for_key=fork['data'][w['key']+'I']['events'][0]
        before,after=w['actions'][0],w['actions'][-1]
        assert before['request']==after['request']
        x=next(v['fork']for v in turns_for_key['views']if 'fork'in v)
        for got,expected in zip(w['actions'],x['answers'],strict=True):
            assert all(got[k]==v for k,v in expected.items())
    c=get('coverage.json')
    groups={k:set(v['active_ids'])for k,v in c['profiles'].items()}
    assert sum(v['steps']for v in c['profiles'].values())==464 and len(groups)==10
    assert len(c['counts'])==10240 and sum(c['counts'])==464*40*8
    assert sum(x==0 for x in c['counts'])==2092 and len(c['splits'])==252
    for t in c['splits']:
        a=set().union(*(groups[k]for k in t['left']));b=set().union(*(groups[k]for k in set(groups)-set(t['left'])))
        assert t['zero']==10240-len(a)and t['later']==len(b-a)and same(t['fraction'],len(b-a)/t['zero'])
    assert same(c['summary']['median_reappearing'],statistics.median(x['fraction']for x in c['splits']))
    post=get('postflight.json')
    assert post['profile_match']and post['archive_digest_match']and not post['live_study_processes']and len(post['shards'])==2
    assert digest('explorer.html')==get('viewer.json')['sha256']
    return dict(files=len(checks),projects=len(jobs),sessions=len(z),turns=turns,main_calls_with_primers=paid,forks=len(updates),fork_calls_with_primer=count,
        delivered={k:r['delivered']for k,r in results['summary']['all'].items()})
if __name__=='__main__':print(audit(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
