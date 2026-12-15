"""Audit native receipts and deliver verified records with no dependency on the model."""
from common import *
import sys,csv,statistics,collections,itertools,math
from projects import JOBS,study_order
from guide import MANUAL,group
from selector import get_plan
import evaluate,transfer,finish
def cases(where):
    return {p.stem:read(p)for p in (HERE/where).glob('*.json')}
def check(record,ident):
    assert record['id']==ident and record['mode']=='live'
    assert not record['errors'] and not record['game_seen']
    assert len(record['calls'])==record['engine_events_in_interval']>0
    for e in record['calls']:
        log=e['engine']
        if e.get('usage'):
            assert e['usage']['completion_tokens']==log['completion_tokens'] and e['usage']['prompt_tokens']==log['prompt_tokens'],ident
        if e.get('phase')=='ordinary':assert e.get('effort')=='xhigh'
    task=record['trial']
    assert record['before'][0]=={nm:digest(val.encode())for nm,val in task['files'].items()}
    assert not record['before'][1]
    assert len(record['native_sha256'])==64
    events=record['flags'].get('decisions',[])
    assert len(events)==len([r for r in record['calls'] if r['phase']=='ordinary'])
    assert all(e['instructions']==digest(task['prompt'].encode())for e in events)
    return True
def summary(rows):
    n=len(rows);t=sum(x['seconds']for x in rows);k=sum(x['success'] for x in rows)
    return dict(n=n,correct=int(k),seconds=round(t,3),per_minute=round(k*60/t,3),median_s=round(statistics.median(x['seconds']for x in rows),3),
        decisions_by_deadline={str(y):sum(x['success']and x['seconds']<=y for x in rows)for y in (15,30,60,90)},
        timeouts=[x['task']for x in rows if not x['timely']],unfinished=[x['task']for x in rows if not x['finished']],
        failed=[x['task']for x in rows if not x['success']],correct_opening_only=[x['task']for x in rows if x['opening'] and not x['reply']],
        scope_mismatch=[x['task']for x in rows if not x['scope']],evidence_missed=[x['task']for x in rows if not x['evidence']],
        used_grammar=[x['task']for x in rows if x['gated']],model_calls=sum(x['model_calls']for x in rows),
        tool_calls=sum(x['tool_calls']for x in rows),generated=sum(x['generated']for x in rows))
def changes(a,b):
    assert {r['task']for r in a}=={r['task']for r in b}
    left={r['task']for r in a if r['success']};right={r['task']for r in b if r['success']}
    n=len(left^right)
    return dict(gains=sorted(right-left),losses=sorted(left-right),both=len(left&right),neither=len(a)-len(left|right),
       sign_p=round(min(1.,2*sum(math.comb(n,i) for i in range(min(len(right-left),len(left-right))+1))/2**n),4))
def primary(data,report=True):
    evaluate.validate()
    locked=read(OUT/'protocol.json')
    assert locked['order']==study_order() and len(data)==54
    assert locked['selector_lock']==sha(OUT/'selector-lock.json')
    for p,d in locked['source'].items():assert sha(ROOT/p)==d,p
    assert locked['projects']==JOBS and locked['manual']=={k:v.record()for k,v in MANUAL.items()}
    for ident,r in data.items():
        assert check(r,ident)
        k=ident[:2]
        assert r['trial']==JOBS[k]
        if ident.endswith('S'):assert r['flags']['plan']==get_plan(JOBS[k]['prompt']).record()
        if ident.endswith('M'):assert r['flags']['plan']==MANUAL[k].record()
        if ident.endswith('A'):assert r['flags']['plan']['kind']=='open'
    rows=[evaluate.grade(data[x])for x in study_order()]
    cohort={a:sorted([r for r in rows if r['arm']==a],key=lambda x:x['task'])for a in 'ASM'}
    subsets={'all':list(JOBS),'structured':[k for k in JOBS if k in evaluate.EXPECTED],'open':[k for k in JOBS if k not in evaluate.EXPECTED],
             'excluding_any_deadline_miss':[k for k in JOBS if all(r['timely'] for r in rows if r['task']==k)]}
    tables={category:{a:summary([r for r in seq if r['task']in keys]) for a,seq in cohort.items()}for category,keys in subsets.items()}
    delta={x+'-'+y:changes(cohort[x],cohort[y])for x,y in itertools.combinations('ASM',2)}
    choices={k:{'expected':group(MANUAL[k]),'cpu':group(get_plan(JOBS[k]['prompt']))}for k in JOBS}
    selector_times=[e['selector_s']for k,r in data.items()if k.endswith('S')for e in r['flags']['decisions']]
    details=dict(agreed=sum(s['expected']==s['cpu'] for s in choices.values()),total=len(choices),
          mismatch={k:v for k,v in choices.items()if v['expected']!=v['cpu']},all=choices,
          total_s=sum(selector_times),worst_call_ms=max(selector_times)*1000)
    usage=dict(engine_calls=sum(r['model_calls'] for r in rows),tools=sum(r['tool_calls']for r in rows),
       submitted=len(rows),completed=sum(r['completed']for r in data.values()),questions=sum(r['question']for r in data.values()),
       cold_prompt_tokens=sum(c['engine']['prompt_tokens']-c['engine']['cached_tokens']for r in data.values()for c in r['calls']),
       generated=sum(r['generated']for r in rows))
    results=dict(tables=tables,changes=delta,selector=details,receipts=usage,notes='Matched ordinary sessions. Grade on requested whole reply before alternate content review. Every started trial counts. Excluding any deadline miss is a sensitivity analysis. A completed clarification can end with native cancellation to avoid a simulated user choice.')
    if report:
        save(OUT/'sessions.json',data);save(OUT/'grades.json',rows);save(OUT/'results.json',results)
        with (OUT/'paired.csv').open('w',newline='',encoding='utf8')as f:
            w=csv.writer(f);w.writerow(['task','family','intended','automatic']+[n+' '+s for n in 'ASM' for s in ['correct','seconds','tools','model calls','grammar']])
            for j,k in enumerate(JOBS):
                w.writerow([k,JOBS[k]['family'],choices[k]['expected'],choices[k]['cpu']]+[cohort[a][j][s] for a in 'ASM'for s in ['success','seconds','tool_calls','model_calls','gated']])
    return results
def late(data,report=True):
    assert len(data)==10
    transfer.lock()
    rows=[]
    for k,t in transfer.TASKS.items():
        r=data[k+'L'];assert check(r,k+'L')
        assert r['trial']=={a:v for a,v in t.items()if a!='expected'}
        terminals=r['flags'].get('terminal',[])
        if not terminals:
            assert not r['completed']
            raw='';x=dict(ready='open',delivery={'text':'','mode':'original','reason':'no final text'},seconds=0.)
        else:
            x=terminals[-1];raw=x['raw']
            assert x['selected']==finish.requested(t['prompt']).record()
            assert x['delivery']==finish.finish(raw,x['ready'])
            if r['completed']:assert x['delivery']['text'].strip()==r['final'].strip(),k
        src=transfer.assess(k,raw,r);got=transfer.assess(k,r['final'],r)
        rows.append(dict(id=k,family=t['family'],raw=raw,final=r['final'],before=src,after=got,mode=x['delivery']['mode'],
            reason=x['delivery']['reason'],shape=x['ready'],seconds=r['wall_s'],extra_s=x['seconds'],model_calls=len(r['calls']),
            tools=[v['name']for v in r['trace']if v.get('event')=='call']))
    result=dict(total=len(rows),before=sum(r['before']['passed']for r in rows),after=sum(r['after']['passed']for r in rows),
        gains=[r['id']for r in rows if not r['before']['passed'] and r['after']['passed']],
        losses=[r['id']for r in rows if r['before']['passed'] and not r['after']['passed']],
        transformed=[r['id']for r in rows if r['mode']=='rendered'],elapsed_s=round(sum(r['seconds']for r in rows),3),
        total_format_ms=round(1000*sum(r['extra_s']for r in rows),4),calls=sum(r['model_calls']for r in rows),records=rows)
    if report:save(OUT/'late-sessions.json',data);save(OUT/'late-results.json',result)
    return result
def status():
    d=cases('receipts')
    k=[x for x in JOBS if all(x+a in d for a in 'ASM')]
    print('sessions',len(d),'fully paired',len(k))
    for a in 'ASM':
        rows=[evaluate.grade(d[i+a])for i in k]
        if not rows:continue
        print(a,sum(r['success']for r in rows),round(sum(r['seconds']for r in rows),1),[r['task']for r in rows if not r['success']])
    if k:print('latest cases',k[-3:])
if __name__=='__main__':
    if sys.argv[1]=='primary':
        v=primary(cases('receipts'));print(json.dumps(v['tables']['all'],indent=1),v['changes'],v['receipts'])
    if sys.argv[1]=='late':
        v=late(cases('late-receipts'));print({k:v[k]for k in v if k!='records'})
    if sys.argv[1]=='status':status()
