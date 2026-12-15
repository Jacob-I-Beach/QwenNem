"""Offline verifier: standard library only. Run inside the research folder. All checks are deterministic."""
import hashlib,json,statistics,csv,io,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def stable(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def valid(t,r):
    if r['stop']!='stop':return False
    txt=r['text'].strip()
    if t['fmt']=='json':
        try:return json.loads(txt)==t['target']
        except ValueError:return False
    if t['fmt']=='exact':return txt==t['target']
    return txt.strip(' *.'+chr(96)).lower()==str(t['target']).lower()
def ratio(x,y):return abs(x-y)<1e-8
def verify(base):
    assert __debug__
    read=lambda n:json.loads((base/(n+'.json')).read_bytes())
    for n in ['study','scale']:assert sha((base/(n+'.patch')).read_bytes())==read(n+'-build')['patch']
    init=read('probe-plan');groups=read('scale-plan')
    assert len(init['jobs'])==2
    num=ctl=orig=rev=0
    data={}
    for tag in ['cal','rep']+groups['schedule']:
        x=read(tag);data[tag]=x['data']
        start,clock,before,first,after,last=x['meta']
        assert before['mask']==after['mask']and first==last and first['size']==sum(u*v for u,v in zip(start['slots'],start['sizes']))
        assert before['hash']==after['hash'] and before['swaps']==after['swaps']==0 and before['n']==973
        assert x['binary']==(init['engine'] if tag in init['jobs']else groups['kernel'])
        ids=[q['id']for q in init['jobs'][tag][1]] if len(tag)==3 else groups['cases'][tag]
        assert ids==[q['id']for q in x['data']]
        for h in x['data']:
            assert len(h['rows'])==120 and h['base']==h['end']
            for j,r in enumerate(h['rows']):
                il=r['layer'];assert il==j//3
                choices=sorted(h['baseline_routes'][il],key=lambda z:-z[1]);sel={e[0]for e in choices}
                assert len(sel)==8
                hit=lambda v:bool(int(before['mask'][il*64+v//4],16) & (1<<(v%4)))
                assert hit(r['evict'])and not hit(r['load'])
                touched=sel&{r['evict'],r['load']}
                rank=r['rank'];assert rank==[0,7,8][j%3]
                if rank==8:
                    assert not touched and r['result']==h['base']and not r['changes']
                    ctl+=1
                else:
                    assert touched=={choices[rank][0]} and all(l>il and c>0 for l,c in r['changes'])
                    num+=1
                    if len(tag)==3:
                        orig+=h['base']['top']!=r['result']['top']
                        rev+=(h['base']['margin']>0)!=(r['result']['margin']>0)
    assert data['cal1']==[x for x in data['cal']if x['id']in groups['cases']['cal1']]
    assert (num,ctl,orig,rev)==(8640,4320,96,1)
    for tag,s in read('scale-results').items():
        rows=[x for x in data[tag]if x['id']in groups['cases'][tag[:3]+'4']]
        pairs=[(q['base'],r)for q in rows for r in q['rows']if r['rank']!=8]
        assert len(pairs)==960 and sum(a['top']!=b['result']['top']for a,b in pairs)==s['flips']
        assert ratio(statistics.mean(abs(a['margin']-b['result']['margin'])for a,b in pairs),s['absolute'])
        assert sum(bool(b['changes'])for a,b in pairs)==s['reroutes']
    lay=read('layers')
    def measure(t,i):
        return statistics.fmean(abs(q['base']['margin']-q['rows'][i*3]['result']['margin'])for q in data[t])
    m=read('map')
    for t in ['cal','rep']:
        assert all(ratio(measure(t,i),m[t]['layers']['1'][i]['absolute'])for i in range(40))
    assert lay['high']==sorted(i for j in range(10) for i in sorted(range(4*j,4*j+4),key=lambda h:(-measure('cal',h),h))[:2])
    assert set(lay['low'])==set(range(40))-set(lay['high'])
    a,b,c=[read('control-'+t)for t in ['stock','adaptive','reset']]
    assert [r['sha']for r in a['rows']]==[r['sha']for r in b['rows']]
    assert all(x['audit']['size']==1651441664 for x in c['records'])
    seq=read('work-plan');result=read('work-results')
    assert len(seq['arms'])==10
    total=0;control=None
    for name in seq['arms']:
        x=read('work-'+name)
        cfg=x['config'];assert cfg['slots']==963 and cfg['test']==name and cfg['ctx']==135168
        answer={};elapsed=0;out=0
        hashes=[r['request']for r in x['rows']]
        if control:assert hashes==control
        control=hashes
        for q,r,l,e in zip(seq['items'],x['rows'],x['usage'],x['records'],strict=True):
            assert (r['n'],r['out'],0)==(l['prompt_tokens'],l['completion_tokens'],l['cached_tokens']) and q['id']==r['id']and r['sha']==sha(r['text'].encode())
            assert e['reset']['reset']==cfg['policy']['reset']
            first=x['records'][0]['before']
            if cfg['policy']['reset']:assert e['before']['hash']==first['hash']
            for step in ['before','prefilled','after']:
                assert int(e[step]['mask'],16).bit_count()==963
                if cfg['policy']['frozen']:assert e[step]['hash']==first['hash']
                for il in range(40):
                    if cfg['policy']['lock']&(1<<il):assert e[step]['mask'][64*il:64*il+64]==first['mask'][64*il:64*il+64]
            if 'area' in q:
                total+=1
                answer.setdefault(q['id'],[]).append((valid(q,r),r['sha']))
                elapsed+=r['wall'];out+=r['out']
        s=result['summary'][name];assert len(answer)==12
        assert s['left']==sum(t[0][0]for t in answer.values())and s['right']==sum(t[1][0]for t in answer.values())
        assert s['same']==sum(x[1]==y[1]for x,y in answer.values())and s['stable']==sum(x[0]and y[0]for x,y in answer.values())
        assert ratio(elapsed,s['seconds']) and out==s['length']
    assert total==240
    native=read('desktop-results');raw=read('agent-attempts');observed=read('observed')
    assert len(raw)==16 and all(t['same_input']for t in observed['matches'].values())
    n=0
    for k,s in native['summary'].items():
        live=read('desktop-'+k);offset=0
        for tag in live['tags']:
            r=raw[tag];v=native['grades'][tag]
            assert not r['errors'] and v['ok']==read('adjudication')[tag][0]
            assert v['strict']==observed['grades'][tag]['ok']
            calls=[y for step in r['events']for y in step['calls']]
            assert calls[0]['engine']['cached_tokens']==0
            assert calls[0]['sha256']==raw[tag[:2]+'A']['events'][0]['calls'][0]['sha256']
            assert all(c['effort']=='xhigh'for c in calls if c['phase']=='ordinary')
            for i,c in enumerate(calls):
                assert live['usage'][offset]==c['engine']
                a=live['records'][offset]
                assert a['reset']['reset']==(i==0 and k=='R')
                if a['reset']['reset']:assert a['before']['hash']==live['records'][0]['before']['hash']
                offset+=1
            assert [x['final'] for x in r['events']]==v['answers']
            assert ratio(sum(x['wall_s']for x in r['events']),v['wall'])
        assert offset==s['calls']==len(live['records'])==len(live['usage']);n+=offset
        assert s['pass_n']==sum(native['grades'][tag]['ok']for tag in live['tags'])
        assert ratio(sum(native['grades'][tag]['wall']for tag in live['tags']),s['wall'])
    code=read('saved-code')
    assert all(v['passed'] and len(v['cases'])==8 for v in code.values())
    assert [x['observed']for x in read('zero-check')['observations']['original']['cases']]==['1','0','1','0','1']
    diag=read('triage');tasks={i['id']:i for i in read('triage-plan')['fixture'].values()}
    assert len(diag)==3
    for w,q in diag.items():
        for k in ('short','wide','thinking','desktop'):
            assert valid(tasks[w],q[k])==q[k]['delivered']
    assert [sum(x[m]['delivered']for x in diag.values())for m in ('short','wide','thinking','desktop')]==[0,0,2,3]
    d=[read('park'+str(z)) for z in (0,4096)]
    for u,v in zip(d[0]['rows'],d[1]['rows'],strict=True):assert u['request']==v['request']and u['text']==v['text']and u['ok']and v['ok']
    assert [sum(v['cached']for v in w['rows'][2::2])for w in d]==[0,19879]
    return dict(probe_questions=108,active=num,inactive=ctl,original_top_changes=orig,original_pair_changes=rev,server_controls=21,short_answers=total,agent_sessions=len(raw),agent_requests=n,diagnostics=3,parking=10)
if __name__=='__main__':print(verify(HERE))
