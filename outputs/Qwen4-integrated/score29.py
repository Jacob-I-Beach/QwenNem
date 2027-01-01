"""Offline project-level totals. No model, installation, network or private study inputs required."""
from pathlib import Path
import json,statistics,math,collections,hashlib,random
def load(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def compare(a,b,labels,margin='pass'):
    keys=sorted(a)
    assert set(keys)==set(b)
    plus=[k for k in keys if b[k][margin]and not a[k][margin]]
    minus=[k for k in keys if a[k][margin]and not b[k][margin]]
    delta=[int(b[k][margin])-int(a[k][margin])for k in keys]
    n=len(keys);d=len(plus)+len(minus)
    # Shared indices keep the time and correctness difference paired.
    rng=random.Random(2991)
    def interval(values):
        s=sorted(values);return [s[len(s)//40],s[len(s)-1-len(s)//40]]
    x=[a[k]['seconds']for k in keys];y=[b[k]['seconds']for k in keys]
    dv=[];tv=[]
    for _ in range(10000):
        idx=rng.choices(range(n),k=n)
        dv.append(sum(delta[j]for j in idx)/n)
        tv.append(1-math.fsum(y[j]for j in idx)/math.fsum(x[j]for j in idx))
    return dict(n=n,won=plus,lost=minus,net=sum(delta),paired_range=interval(dv),time_saved=1-math.fsum(y)/math.fsum(x),
        time_range=interval(tv),faster=sum(t<s for s,t in zip(x,y)),p=min(1,2*sum(math.comb(d,i)for i in range(min(len(plus),len(minus))+1))/2**d),
        time_delta_by_topic={t:math.fsum(s-r for k,s,r in zip(keys,x,y)if labels[k]['area']==t)for t in sorted(set(v['area']for v in labels.values()))})
def one(row,judge):
    ev=row['attempt']['turns'];obs=row['telemetry']
    assert len(ev)==len(obs)
    assert isinstance(judge['pass'],bool)and judge['rationale']
    m=row['attempt']
    if judge['pass']:
        assert not (judge['unwanted']or judge['unsupported']or m['transient']or m['private_effects'])
        assert all(q['stop']in ['end_turn','question']for q in ev)
        assert all(o['wall']<90.25 for o in obs)
        assert m.get('checks',{'passed':True})['passed']
    ops=[r for e in ev for r in e['actions']if 'op'in r]
    rs=[r for e in ev for r in e['actions']if 'result'in r]
    calls=[q for v in obs for q in v['calls']]
    wall=math.fsum(t['wall']for t in obs)
    return dict(**judge,seconds=wall,first_s=obs[0]['first_text'],operations=len(ops),requests=len(calls),
        question=any(e['stop']=='question'or bool(e['questions'])for e in ev),permissions=any(e['stop']=='permission'for e in ev),
        deadline=any(e['stop']=='deadline'for e in ev),tool_errors=sum(r['error']for r in rs),
        unavailable=any(e['stop']in ['deadline','permission','error']for e in ev),
        transient=m['transient']is True,code_ok=m.get('checks',{}).get('passed'),
        generated=sum(c['engine']['completion_tokens']for c in calls),fresh_input=sum(c['engine']['prompt_tokens']-c['engine']['cached_tokens']for c in calls),
        prefill=math.fsum(c['engine']['prefill_ms']for c in calls)/1000,decode=math.fsum(c['engine']['decode_ms']for c in calls)/1000,
        helper=sum(q['phase']=='auxiliary'for q in calls),retry=sum(q['phase']=='read-retry'for q in calls),
        cues=sum(bool(v['cue'])for e in obs for v in e['choices']),
        direct=sum(q['phase']=='ordinary'and q['effort']=='none'for q in calls),
        extra_high=sum(q['phase']=='ordinary'and q['effort']=='xhigh'for q in calls))
def stats(v):
    n=len(v);s={}
    for field in ['pass','core','deadline','permissions','question','unwanted','unsupported','avoidable','transient','requests','generated','operations','fresh_input','direct','extra_high','helper','retry','cues','tool_errors','prefill','decode']:
        add = math.fsum if field in ('prefill','decode') else sum
        s[field]=add(q[field] for q in v)
    w=sorted(q['seconds']for q in v);t=math.fsum(w)
    start=[q['first_s']for q in v if q['first_s']is not None]
    s.update(n=n,wall=t,median=statistics.median(w),p90=w[math.ceil(.9*n)-1],per_min=60*s['pass']/t,median_visible=statistics.median(start)if start else None,
        has_visible=len(start),clean=sum(x['pass']and not x['avoidable']for x in v),code_ok=sum(x['code_ok']is True for x in v))
    return s
def aggregate(root,arms='ABC'):
    protocol=load(root/'protocol.json');labels=load(root/'criteria.json')['projects']
    assert sha(root/'projects.json')==protocol['tasks']and sha(root/'criteria.json')==protocol['rubric']
    outcomes=load(root/'observations.json');verdict=load(root/'verdicts.json')
    jobs=load(root/'projects.json');groups={};totals={};topics={}
    for t in arms:
        rows={k:one(outcomes[k+t],verdict[k+t])for k in labels}
        groups[t]=rows
        for k,q in rows.items():
            if q['pass']:assert len(outcomes[k+t]['attempt']['turns'])==len(jobs[k]['prompts'])
        totals[t]=stats(list(rows.values()))
        for topic in sorted({v['area']for v in labels.values()}):
            topics.setdefault(topic,{})[t]=stats([v for k,v in rows.items()if labels[k]['area']==topic])
    paired={x+y:compare(groups[x],groups[y],labels)for x,y in [('A','B'),('B','C'),('A','C')]+([('A','D'),('D','C')]if 'D'in arms else[])}
    a,c=totals['A'],totals['C']
    paths=dict(delivery=c['pass']-a['pass']>=5 and c['wall']<=a['wall'],speed=c['pass']>=a['pass']and c['wall']<=.7*a['wall'],
               effect_ok=c['unwanted']<=a['unwanted'],interrupt_ok=c['avoidable']<=a['avoidable'])
    paths['passes']=bool((paths['delivery']or paths['speed'])and paths['effect_ok']and paths['interrupt_ok'])
    return dict(totals=totals,paired=paired,gate=paths,topics=topics,projects=groups)
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    print(aggregate(root,load(root/'release.json')['arms'])['totals'])
