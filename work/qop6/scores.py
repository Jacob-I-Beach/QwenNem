"""Verify native receipts without inference. No special-case answer keys are passed to the agent."""
from base import *
from items import JOBS,GROUPS,order
from assess import grade,KINDS,ops,controls
import itertools,statistics,collections,math,csv,sys
def load_all(where='receipts'):
    return {p.stem:read(p) for p in sorted((HERE/where).glob('*.json'))}
def audit_row(r,t,arm):
    assert r['mode']=='live'and r['trial']==t
    assert r['id'].endswith(arm)and not r['game_seen'] and not r['errors']
    assert r['before']==[{k:digest(v.encode())for k,v in t['files'].items()},{}]
    assert r['engine_events_in_interval']==len(r['calls'])>0
    ordinary=[c for c in r['calls']if c['phase']=='ordinary']
    assert ordinary and all(c['effort']=='xhigh' for c in ordinary)
    views=r['flags']['model_view']
    assert len(views)==len(ordinary)
    assert all(v['latest_user_present']and v['neutral']and bool(v['guidance'])==(arm in ('P','E'))for v in views)
    if arm!='E':assert all(v['records']==0 for v in views)
    for c in r['calls']:
        assert 'engine'in c
        if c.get('usage'):
            for label in ['prompt_tokens','completion_tokens']:
                assert c['usage'][label]==c['engine'][label],(r['id'],label)
        if c['phase']=='request_reader':
            assert arm=='F' and c['duration']==r['flags']['classification']['seconds'] and 0<c['duration']<=r['wall_s']
        else:assert c['end_s']>=c['start_s']
    assert len(r['native_sha256'])==64
    return True
def summarize(rows,groups=GROUPS):
    s=sum(x['success']for x in rows)
    t=sum(x['wall_s']for x in rows)
    passed={x['task']for x in rows if x['success']}
    allkeys={x['task']for x in rows}
    sets=[g for g in groups if set(g)<=allkeys]
    return dict(n=len(rows),passed=s,clean_success=sum(x['disciplined']for x in rows),total_s=round(t,4),median_s=round(statistics.median(x['wall_s']for x in rows),3),
        per_min=round(s*60/t,4),whole_pairs=sum(set(g)<=passed for g in sets),n_pairs=len(sets),
        missed=[x['task']for x in rows if not x['success']],deadline=[x['task']for x in rows if not x['timely']],
        wrong_effects=[x['task']for x in rows if not x['file_match']],out_of_scope_attempts=[x['task']for x in rows if x['out_of_scope_attempt']],
        evidence_miss=[x['task']for x in rows if not x['evidence']],questions=[x['task']for x in rows if x['question']],
        calls=sum(x['calls']for x in rows),tools=sum(x['tool_count']for x in rows),tokens=sum(x['tokens']for x in rows),
        unnecessary_work=sum(x['tool_count']for x in rows if x['task']in ('01','13','17')),
        direct_targets=sum(x['first']=='chat' for x in rows if x['task']in ('01','13','17')),
        by_time={str(d):sum(x['success']and x['wall_s']<=d for x in rows) for d in (15,30,60,90)})
def compare(left,right,groups=GROUPS):
    good={x['task'] for x in left if x['success']};other={x['task']for x in right if x['success']}
    blocks=[len(set(g)&other)-len(set(g)&good) for g in groups]
    n=sum(bool(v)for v in blocks)
    perms=[sum(a*b for a,b in zip(blocks,x))for x in itertools.product((-1,1),repeat=len(blocks))]
    return dict(gains=sorted(other-good),losses=sorted(good-other),shared=len(good&other),family_deltas=blocks,
        family_permutation_descriptive=round(sum(abs(x)>=abs(sum(blocks)) for x in perms)/len(perms),5),
        diff_s=round(sum(x['wall_s']for x in right)-sum(x['wall_s']for x in left),3))
def compute(data):
    check=read(OUT/'protocol.json')
    assert check['candidate']==sha(OUT/'candidate-lock.json')and check['tasks']==JOBS and check['trial_order']==order()
    for p,v in check['source'].items():assert sha(ROOT/p)==v,p
    assert len(data)==len(set(z['session']for z in data.values()))==54
    assert sorted(data,key=lambda k:data[k]['submitted'])==order()
    assert all(audit_row(x,JOBS[k[:2]],k[2])for k,x in data.items())
    rows=[grade(data[key])for key in sorted(data)]
    arms={a:[x for x in rows if x['arm']==a] for a in 'APE'}
    by_arm={k:summarize(v) for k,v in arms.items()}
    comparisons={a+b:compare(arms[a],arms[b])for a,b in itertools.combinations('APE',2)}
    contrasts={}
    for a,b in itertools.combinations('APE',2):
        cmp=[]
        for key in JOBS:
            start=[next(c for c in data[key+k]['calls']if c['phase']=='ordinary')for k in (a,b)]
            cmp.append(dict(task=key,normalized_first=start[0]['normalized']==start[1]['normalized'],same_bytes=start[0]['sha256']==start[1]['sha256'],
               same_first_tool=grade(data[key+a])['first']==grade(data[key+b])['first'],same_reply=grade(data[key+a])['result']==grade(data[key+b])['result']))
        contrasts[a+b]=cmp
    evidence={k:x['flags']['model_view'] for k,x in data.items()if k.endswith('E')}
    events={field:sorted(k for k,w in evidence.items()if any(e[field]for e in w)) for field in ('records','calc_notice','write_notice','readback_notice','failed_notice')}
    paired={k:[g for g in GROUPS if all(next(x['success']for x in arms[k] if x['task']==i)for i in g)]for k in 'APE'}
    notes=dict(model_calls=sum(x['calls']for x in rows),tools=sum(x['tool_count']for x in rows),sessions=len(rows),cancelled_for_question=sum(x['question']for x in rows),
       initial_seen={a:sum(data[k+a]['flags']['model_view'][0]['guidance']>0 for k in JOBS)for a in 'APE'},
       no_project_slug=all(v['neutral']for r in data.values()for v in r['flags']['model_view']))
    results=dict(summary=by_arm,comparisons=comparisons,complete_families=paired,checks=notes,record_coverage=events,requests=contrasts,
        limits='One trial per task per arm. Nine related pairs. Sessions have distinct directory IDs and can have different cache histories. The normalizing digest masks only the temporary workspace identifier. The sign permutation over whole families is descriptive. It cannot guarantee a general effect. The E arm receives no event state on the first request.')
    return results,rows
def saveall():
    d=load_all();r,rows=compute(d)
    save(OUT/'sessions.json',d);save(OUT/'grades.json',rows);save(OUT/'results.json',r)
    with (OUT/'paired.csv').open('w',encoding='utf8',newline='')as f:
        out=csv.writer(f);fields=['success','wall_s','tool_count','first','scope','evidence','question']
        out.writerow(['Task','Family','Wanted']+[a+' '+col for a in 'APE'for col in fields])
        for k,item in JOBS.items():
            out.writerow([k,item['family'],KINDS[k]]+[grade(d[k+a])[col]for a in 'APE'for col in fields])
    print(json.dumps({k:v for k,v in r.items()if k!='requests'},indent=2))
def progress():
    d=load_all();ks=[k for k in JOBS if all(k+a in d for a in 'APE')]
    print(len(d),'sessions and',len(ks),'fully paired tasks')
    for k in ks:
        print(k,*(f'{a} {int(y["success"])} {y["first"]} {y["tool_count"]} tools {y["wall_s"]:.1f}s' for a in 'APE' if (y:=grade(d[k+a]))))
    for k,x in d.items():audit_row(x,JOBS[k[:2]],k[2])
if __name__=='__main__':
    if sys.argv[1]=='status':progress()
    else:saveall()
