"""Offline comparisons. The unit of replication is a project, never a generated token or a seed."""
from pathlib import Path
import json,hashlib,math,collections,random,statistics
def load(p):return json.loads(p.read_bytes())
def interval(values):
    s=sorted(values);return [s[len(s)//40],s[-len(s)//40-1]]
def compare(pairs):
    n=len(pairs)
    rng=random.Random(420042)
    def bootstrap():
        subset=rng.choices(pairs,k=n)
        return (math.fsum(b[0]-a[0]for a,b in subset)/n,1-math.fsum(b[1]for a,b in subset)/math.fsum(a[1]for a,b in subset))
    d,t=zip(*(bootstrap()for _ in range(10000)))
    return dict(n=n,score_delta=statistics.mean(b[0]-a[0]for a,b in pairs),score_interval=interval(d),
            time_saved=1-math.fsum(b[1]for a,b in pairs)/math.fsum(a[1]for a,b in pairs),time_interval=interval(t))
def direct(root):
    plan=load(root/'direct-plan.json');data=load(root/'direct.json');rows=data['rows']
    assert len(rows)==64
    out={}
    for t,row in enumerate(plan['tasks']):
        k=row['id'];group=[v for v in rows if v['id']==k]
        assert len(group)==4 and {v['seed']for v in group if v['mode']=='direct'}==set(plan['seeds'])
        per={}
        for x in group:
            a=x['answer'].strip()
            ok=x['stop']=='stop' and a==row['target']
            assert x['passed']==ok
            # Extra working on the order example or boldface on the counting answer.
            meaning=ok or (x['stop']=='stop'and ((k=='11'and a.splitlines()[-1:] == ['31 T48'])or(k=='12'and a.strip('*')=='3')))
            tag='G' if x['mode']=='greedy'else'JKL'[plan['seeds'].index(x['seed'])]
            per[tag]=dict(exact=ok,meaning=meaning,answer=x['answer'],seconds=x['wall'],stop=x['stop'])
        assert set(per)==set('GJKL')
        out[k]=per
    return dict(by_item=out,totals={arm:{f:(math.fsum if f=='seconds' else sum)(v[arm][f]for v in out.values())for f in ['exact','meaning','seconds']}for arm in 'GJKL'})
def line(row):
    t=row['attempt']['turns'];j=row['grade'];q=row['telemetry']
    assert len(t)==len(q)
    if j['delivered']:
        assert j['core'] and not j['unwanted']and not j['unsupported']
        assert not row['attempt']['private_effects']and row['attempt'].get('checks',{'passed':True})['passed']
        assert all(e['stop'] in ('end_turn','question') and r['wall']<=150.3 for e,r in zip(t,q,strict=True))
    calls=[c for v in q for c in v['calls']]
    first=[v['first']for v in q if v['first']is not None]
    tools=[v for turn in t for v in turn['actions'] if 'op'in v]
    responses=[v for turn in t for v in turn['actions'] if v.get('result')in ('read_source','compute_check','read_file')and not v['error']]
    same=sum(sum(max(0,count-1)for count in collections.Counter((v['result'],v['text'])for v in turn['actions'] if v in responses).values())for turn in t)
    return dict(**j,wall=math.fsum(v['wall']for v in q),early=bool(j['delivered'] and all(r['wall']<=90.25 for r in q)),
        deadline=any(y['stop']=='deadline'for y in t),permission=any(y['stop']=='permission'for y in t),question=any(y['stop']=='question'for y in t),
        first_text=first[0]if first else None,tools=len(tools),repeated_observations=same,
        requests=len(calls),helpers=sum(c['phase']!='ordinary'for c in calls),
        fresh=sum(c['engine']['prompt_tokens']-c['engine']['cached_tokens']for c in calls),
        decode=math.fsum(c['engine']['decode_ms']for c in calls)/1000,prefill=math.fsum(c['engine']['prefill_ms']for c in calls)/1000,
        tokens=sum(c['engine']['completion_tokens']for c in calls),old_cap=sum(c['phase']=='ordinary'and c['engine']['completion_tokens']>1536 for c in calls))
def summary(cases):
    fields=['core','delivered','early','deadline','permission','question','unsupported','avoidable','unwanted','tools','requests','helpers','fresh','decode','prefill','tokens','old_cap','repeated_observations','wall']
    d={key:(math.fsum if key in ('decode','prefill','wall') else sum)(v[key]for v in cases)for key in fields}
    w=sorted(v['wall']for v in cases)
    return dict(d,n=len(cases),median=statistics.median(w),p90=w[math.ceil(.9*len(w))-1],per_min=d['delivered']*60/d['wall'],decode_rate=d['tokens']/d['decode'])
def aggregate(root):
    rows=load(root/'evidence.json');keys=sorted(load(root/'projects.json'))
    assert set(rows)=={k+a for k in keys for a in 'GJKL'}
    m={t:line(v)for t,v in rows.items()}
    arms={tag:summary([m[k+tag]for k in keys])for tag in 'GJKL'}
    arms['sampled']=summary([m[k+tag]for k in keys for tag in 'JKL'])
    profile={}
    for k in keys:
        a=m[k+'G'];b=[m[k+t]for t in 'JKL'];n=sum(v['delivered']for v in b)
        profile[k]=dict(greedy=a['delivered'],wins=n,sampled=n/3,seconds=statistics.mean(x['wall']for x in b),cold=a['wall'],
             varied=0<n<3,answer_differences=len({tuple(t['answer']for t in rows[k+arm]['attempt']['turns'])for arm in 'JKL'}))
    d={}
    for name,subset in [('all',keys),('new',keys[2:]),('anchors',keys[:2])]:
        d[name]=compare([((int(profile[k]['greedy']),profile[k]['cold']),(profile[k]['sampled'],profile[k]['seconds']))for k in subset])
        d[name].update(greedy=sum(profile[k]['greedy']for k in subset),total_sampled=sum(profile[k]['wins']for k in subset),all_correct=sum(profile[k]['wins']==3 for k in subset),never_correct=sum(profile[k]['wins']==0 for k in subset))
    a,b=arms['G'],arms['sampled']
    benefit=b['delivered']/3-a['delivered']
    gate=dict(net=benefit,time_ratio=b['wall']/3/a['wall'],quality=benefit>=2 and b['wall']/3<=a['wall']*1.1,
           time=benefit>=0 and b['wall']/3<=a['wall']*.8,safe=b['unwanted']/3<=a['unwanted'])
    gate['passes']=gate['safe']and(gate['time']or gate['quality'])
    return dict(arms=arms,projects=profile,paired=d,gate=gate,detail=m,direct=direct(root))
if __name__=='__main__':print(aggregate(Path(__file__).resolve().parent)['gate'])
