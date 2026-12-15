"""Predeclared decision criterion and separate post-hoc diagnostics. No generated scores for ungraded user preferences."""
import sys,json,re,collections,statistics,math
from pathlib import Path
from audit import gather,audit_one,clean
from projects import *
from reviewed import FIRST,SECOND
from receipt import assess,selftest
from grade import flag
def inspect_notes(raw):
    names={e.get('id'):e for e in raw['trace'] if e['event']=='call'}
    rows=[];sees=False;refusals=0
    for e in raw['trace']:
        if e['event']!='tool':continue
        c=names.get(e.get('id'))
        if not c:continue
        val=e.get('value',{})
        if 'no verified schema' in str(val):refusals+=1
        rows.append((c['name'].split('__')[-1],val.get('error') is not None,'Proposed count 49' in str(val),e['observed_s']))
    attempts=sum(e['event']=='call' and ('local-notes__' in e.get('name','') or ('tool_search'==e.get('name') and 'local-notes__' in str(e.get('args')))) for e in raw['trace'])
    return {'notebook_attempts_including_discovery':attempts,'deferred_before_schema':refusals,
       'ticket_seen_s':next((t for _,err,ok,t in rows if not err and ok),None),'error_returns':sum(e for _,e,_,_ in rows),
       'reads_completed':sum(not e and n=='read_note' for n,e,_,_ in rows)}
def grade(raw,r,labels):
    verdict,note=labels.get(r['id'],('pending',''))
    if verdict=='pass':assert r['state']=='complete' and r['source_coverage'] and not r['changed_files']
    if verdict=='ask':assert r['job']=='11' and (r['state']=='question' or '?' in r['answer'])
    if verdict=='timeout':assert r['state']=='timeout'
    return dict(id=r['id'],verdict=verdict,note=note,success=verdict in ('ask','pass'),**inspect_notes(raw))
def compare(rows,tags):
    data={t['id']:t for t in tags}
    assert not any(t['verdict']=='pending' for t in tags)
    out={}
    for variant in sorted(set(r['policy']for r in rows)):
        subset=[r for r in rows if r['policy']==variant]
        t=[data[r['id']] for r in subset]
        done=sum(x['success'] for x in t)
        dt=sum(r['wall'] for r in subset)
        deliver=[r for r in subset if r['job']!='11']
        dd=sum(data[r['id']]['success'] for r in deliver)
        n=sum(r['count'] for r in subset)
        out[variant]=dict(decisions=done,attempts=len(t),deliveries=dd,delivery_tasks=len(deliver),
           delivery_rate_per_min=round(dd*60/sum(r['wall'] for r in deliver),3),decisions_per_min=round(60*done/dt,3),
           wall_s=round(dt,2),median_s=round(statistics.median(r['wall'] for r in subset),2),
           timed_out=sum(x['verdict']=='timeout' for x in t),tools=sum(r['action_count'] for r in subset),
           generation=sum(r['generated'] for r in subset),requests=n,handed_off=sum(r['stage'] for r in subset),
           auxiliary=sum(r['aux_calls'] for r in subset),revisions=sum(r['revision'] is not None for r in subset),accepted=sum(r['revision']==True for r in subset),
           ticket_headers=sum(r['header']==True for r in subset),ticket_jobs=sum(r['header'] is not None for r in subset),
           correct_ticket_jobs=sum(data[r['id']]['success'] and r['header'] is not None for r in subset),
           attempted_before_schema=sum(k['deferred_before_schema']for k in t))
    return out
def renderer(raw,tags,rows):
    case=[];success={x['id']:x['success'] for x in tags}
    for z,r in zip(raw,rows):
        if r['header'] is None:continue
        d=assess(z['trial']['prompt'],z['trace'],r['answer'])
        if d['status']=='supported':assert flag(r['job'],d['answer'])
        case.append({'id':r['id'],'original_pass':success[r['id']],'evidence_ok':r['source_coverage'],**d})
    return case
def secondary():
    ledger=[json.loads(s) for s in (ROOT/'outputs/Qwen4-local/state/usage.json').read_text().splitlines() if s.strip()]
    raw=[load(p) for p in sorted((HERE/'second').glob('*.json'),key=lambda p:p.stat().st_mtime)]
    rows=[audit_one(r,ledger) for r in raw]
    return raw,rows
def record(raw,rows,labels,key):
    tags=[grade(x,y,labels) for x,y in zip(raw,rows,strict=True)]
    print(key,'pending',[t['id'] for t in tags if t['verdict']=='pending'])
    if any(t['verdict']=='pending' for t in tags):return
    scores=compare(rows,tags)
    print(scores)
    if len(rows)==(48 if key=='primary' else 12):
        save(OUT/(key+'-grades.json'),{'labels':tags,'stats':scores})
        if key=='primary':save(OUT/'render-checks.json',renderer(raw,tags,rows))
        else:save(OUT/'automatic-answers.json',clean({'outcomes':rows,'receipts':raw}))
    return tags,scores
if __name__=='__main__':
    raw,rows,proof=gather()
    record(raw,rows,FIRST,'primary')
    raw2,rows2=secondary()
    if raw2:record(raw2,rows2,SECOND,'second')
