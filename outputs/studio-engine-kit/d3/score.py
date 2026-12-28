"""Separately measure answer, support, contract, action and elapsed time."""
import cases,database,hashlib,json,random,collections,statistics,re
lookup={r['id']:r for r in cases.items}
arms=['base','frozen','single','varied']
def key(r):return cases.signature([r['id'],r['answer']])[:10]
def automated(r):
    task=lookup[r['id']]
    text=r['answer'];code=r['id'];want=task['goal']
    if not text:return 'absent','No final text.'
    if task['domain']=='SQL':
        v=database.assess(code,text)
        if v['delivered']:return 'pass','The original query passed all six populations.'
        if v['core']:return 'format','The query alone passed every fixture. The complete reply was not a single query.'
        return 'wrong','Query failed one or more fixtures even after allowing one extracted SQL block.'
    if code.startswith('proof'):
        if text==want:return 'pass','Exact requested sentence.'
        if want in text:return 'format','Correct sentence with unrequested wrapping or more text.'
        return None
    if code.startswith('seating')or code in ('caption0','orchard0'):
        if text.lower()==want.lower():return 'pass','Exact requested value.'
        if text.lower().strip(" *_.'“”"+chr(34)+chr(96))==want.lower():return 'format','The requested value had additional punctuation or markup.'
        if not re.search(r'\b'+re.escape(want)+r'\b',text,re.I):
            if code.startswith('seating')and re.search(r'\b\d{2}[A-Z]\b',text,re.I):
                return 'wrong','Wrong seat.'
    return None
def audit(r,labels):
    c=lookup[r['id']];x=automated(r)or labels[key(r)]
    label,why=x
    assert label in ('pass','support','format','wrong','absent')
    needed=c['read']is not None
    calls=r['actions'];valid=[a['argument']for a in calls if a['hit']]
    route=(len(calls)==1 and valid==[c['read']])if needed else not calls
    stop=r['usage'][-1]['finish']=='stop';time_ok=r['ms']<=90000
    return dict(key=key(r),grade=label,review=why,needed=needed,read=bool(calls),route=route,request_right=bool(needed and c['read']in valid),
        core=label in ('pass','format','support'),supported=label in ('pass','format'),contract=label=='pass',
        stop=stop,on_time=time_ok,passed=label=='pass'and stop and time_ok and route,domain=c['domain'],family=c['family'])
def key_case(r):return (r['id'],r['effort'],r['order'])
def stat(rows):
    n=len(rows);assert n
    successes=sum(r['passed'] for r in rows)
    ms=sum(r['ms'] for r in rows)
    family=collections.defaultdict(list)
    for r in rows:family[r['family']].append(r)
    counts={k:sum(int(r[k])for r in rows)for k in ('core','supported','contract','route','passed','on_time','stop')}
    pos=[v for v in rows if v['domain']=='Tools'and v['needed']]
    neg=[v for v in rows if v['domain']=='Tools'and not v['needed']]
    return dict(n=n,**counts,read_needed=sum(r['route']for r in pos),read_any=sum(r['request_right']for r in pos),needed=len(pos),
        extra=sum(r['read']for r in neg),avoid=len(neg),lookups=sum(len(r['actions'])for r in rows),
        paired=sum(all(r['passed']for r in x)for x in family.values()),families=len(family),
        reasons=dict(collections.Counter(r['grade']for r in rows)),ms=ms,median=statistics.median(v['ms']for v in rows),
        by_minute=round(successes*60000/ms,4),generated=sum(u['completion_tokens']for r in rows for u in r['usage']),
        calls=sum(len(r['usage'])for r in rows),words=sum(len(r['answer'].split())for r in rows))
def paired(a,b,field='passed',boot=False):
    x={key_case(r):r for r in a};y={key_case(r):r for r in b}
    assert x.keys()==y.keys()and len(x)==len(y)==len(a)==len(b)
    wins=[];losses=[];ties=0;time=[0,0];both=0;fam=collections.defaultdict(list)
    for k in sorted(x):
        i=x[k];j=y[k];delta=int(j[field])-int(i[field])
        if delta>0:wins.append('/'.join(k))
        if delta<0:losses.append('/'.join(k))
        fam[i['family']].append(delta)
        if i[field]and j[field]:
            both+=1;time[0]+=i['ms'];time[1]+=j['ms']
        ties+=int(i['answer']==j['answer'])
    info=dict(net=len(wins)-len(losses),won=wins,lost=losses,both=both,joint_ms=time,identical=ties,
              faster=sum(y[k]['ms']<x[k]['ms']for k in x))
    if boot:
        data=[sum(v)/len(v)for v in fam.values()]
        assert len({len(v)for v in fam.values()})==1
        rng=random.Random(181203)
        arr=sorted(100*sum(rng.choices(data,k=len(data)))/len(data)for _ in range(10000))
        info.update(interval_pp=[round(arr[j],3)for j in (249,9749)])
    return info
def routes(g):
    groups=collections.defaultdict(list)
    for r in g:groups[(r['id'],r['effort'])].append(r)
    assert len(groups)==24 and all(len(v)==2 for v in groups.values())
    return dict(changes=sorted('/'.join(k) for k,v in groups.items()if v[0]['route']!=v[1]['route']),
        switches=sorted('/'.join(k) for k,v in groups.items()if v[0]['read']!=v[1]['read']),
        stable_correct=sum(all(x['route']for x in v)for v in groups.values()),
        stable_delivery=sum(all(x['passed']for x in v)for v in groups.values()),
        stable_wrong=sum(not any(x['route']for x in v)for v in groups.values()),
        all_four=sum(all(r['passed']for r in g if r['id']==k)for k in set(r['id']for r in g)))
def summarize(v):
    p={};t={};sets={};u={}
    for arm in arms:
        allrows=[r for r in v if r['arm']==arm]
        assert len(allrows)==(48 if arm=='single'else 68)
        if arm!='single':
            primary=allrows[:32]
            sets[arm]=primary
            p[arm]=stat(primary)
            p[arm]['areas']={a:stat([r for r in primary if r['domain']==a])for a in sorted(set(r['domain']for r in primary))}
        tools=[r for r in allrows if r['domain']=='Tools'];u[arm]=tools
        t[arm]=dict(overall=stat(tools),stability=routes(tools))
        for e in ('high','none'):
            t[arm][e]=stat([r for r in tools if r['effort']==e])
            for k in ('0123','2301'):
                t[arm][e+'-'+k]=stat([r for r in tools if r['effort']==e and r['order']==k])
    diffs={k:{m:paired(sets['base'],sets[k],m,True)for m in ('passed','core','contract')}for k in ('frozen','varied')}
    tool_diff={a+'-'+b:{field:paired(u[a],u[b],field,True)for field in ('route','passed')}for a,b in [('base','frozen'),('base','single'),('single','varied'),('base','varied')]}
    return dict(primary=p,tools=t,paired=diffs,actions=tool_diff)
def disposition(r):
    return [r['id'],r['order'],r['effort'],r['actions'],r['answer'],[(u['prompt_tokens'],u['completion_tokens'],u['finish'])for u in r['usage']]]
