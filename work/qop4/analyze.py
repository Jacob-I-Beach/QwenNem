"""Receipt-backed outcome and cost analysis. No inference and no access to private user files."""
from audit import *
import tempfile
from route import dispatch,run_files,single,ROUTES
def tab(rows):
    yes=[x for x in rows if x['success']]
    wall=sum(min(90,x['elapsed']) for x in rows)
    return dict(count=len(rows),success=len(yes),total_s=round(wall,4),median_s=round(statistics.median(x['elapsed']for x in rows),3),
        successes_per_minute=round(len(yes)*60/wall,3) if wall else None,tokens=sum(x['tokens']for x in rows),
        pass_by_s={str(c):sum(x['elapsed']<=c for x in yes)for c in [15,30,60,90]},
        spoiled_effects=[r['key'] for r in rows if r['artifact'] and r['artifact']['applied'] and not r['success']],
        withheld=[r['key'] for r in rows if r['finish']=='withhold'],
        missed=[r['key'] for r in rows if not r['success']],paths=dict(collections.Counter(r['decision']for r in rows)))
def differences(a,b):
    base={r['key']for r in a if r['success']};new={r['key']for r in b if r['success']}
    assert [r['key']for r in a]==[r['key']for r in b]
    n=len(a);plus=len(new-base);minus=len(base-new);diff=plus-minus
    d=plus+minus
    # Exact two-sided sign-test probability conditional on discordant projects. Descriptive only.
    p=min(1,2*sum(math.comb(d,i)for i in range(min(plus,minus)+1))/2**d)
    return dict(n=n,rescues=sorted(new-base),losses=sorted(base-new),net=diff,shared=len(new&base),neither=n-len(new|base),
      sign_probability=round(p,5),extra_seconds=round(sum(min(90,r['elapsed'])for r in b)-sum(min(90,r['elapsed'])for r in a),3))
def scan():
    root=ROOT_RUN
    return {pair(r):r for d in root.iterdir() if d.is_dir() for r in items(d)}
def spot(by):
    facts={}
    with tempfile.TemporaryDirectory() as tmp:
        for key,r in by.items():
            a=single(r,Path(tmp)/uid(r))
            facts[key]=grade.score(JOBS[r['key']],r['answer'],r['finish'],a['artifact'])
    return facts
def longer(by,passes):
    spec=read(OUT/'protocol.json')
    picks=[]
    for key in sum(spec['split'],[]):
        if JOBS[key]['cohort']!='fresh':continue
        if any((i:=('first',k,key)) in by and not passes[i] and by[i]['near_cap'] for k in (8,12)):picks.append(key)
    return picks[:2]
def progress(by):
    ok=spot(by)
    for mode,k in [('draft',8),('first',8),('first',12),('fix',8),('redo',8),('redo',12),('sample',8),('sample',12),('long',8),('long',12)]:
        keys=[i for i in by if i[:2]==(mode,k) and JOBS[i[2]]['cohort']=='fresh']
        if not keys:continue
        print(mode,k,sum(ok[i]for i in keys),'/',len(keys),round(sum(by[i]['wall_s'] for i in keys),1),'s',sum(by[i]['near_cap'] for i in keys),'near cap','misses',[(i[2],by[i]['answer'][:50].replace('\n',' '))for i in keys if not ok[i]])
    print('Long selection',longer(by,ok))
def analyze(by,tag):
    dest=HERE/'receipts'/tag
    if dest.exists():raise FileExistsError(dest)
    dest.mkdir(parents=True)
    measured={};variants=[]
    for i,r in by.items():
        t=JOBS[r['key']]
        a=single(r,dest/uid(r))
        a.update(key=t['key'],mode=r['mode'],k=r['k'],id=uid(r),check=r['check']['status'],
            success=bool(a['timely'] and grade.score(t,r['answer'],r['finish'],a['artifact'])),near_cap=r['near_cap'])
        measured[i]=a
    save(OUT/'attempts.json',list(measured.values()))
    plan={}
    for key,t in JOBS.items():
        for policy in ROUTES:
            route=dispatch(policy,key,by)
            result=run_files(route,dest/(policy+'-'+key))
            result['success']=bool(result['timely'] and grade.score(t,result['raw_answer'],result['finish'],result['artifact']))
            result['cohort']=t['cohort']
            plan[(key,policy)]=result
    save(OUT/'deliveries.json',list(plan.values()))
    output={}
    for cohort in ['fresh','known']:
        ks=[k for k,t in JOBS.items()if t['cohort']==cohort]
        sel={route:[plan[k,route]for k in ks]for route in ROUTES}
        output[cohort]={'summary':{p:tab(rows)for p,rows in sel.items()},
                    'paired':{p+'-to-'+q:differences(sel[p],sel[q])for p,q in [('F8','B8'),('B8','B12'),('B8','T8'),('B8','R8'),('R8','R12'),('T8','R8')]}}
    spec=read(OUT/'protocol.json')
    fresh=[k for k in JOBS if JOBS[k]['cohort']=='fresh']
    paired={}
    for mode in ('first','sample','long'):
        for k in (8,12):
            selected=[i for i in by if i[:2]==(mode,k)and i[2] in fresh]
            if not selected:continue
            paired[f'{mode}-{k}']=dict(n=len(selected),correct=sum(measured[i]['success'] for i in selected),
                at_cap=[i[2] for i in selected if by[i]['near_cap']],
                whole_tokens=sum(by[i]['timings']['predicted_n']for i in selected),reasoning_reencoded=sum(by[i]['reasoning_tokens_reencoded']for i in selected),
                decode_rate=round(1000*sum(by[i]['timings']['predicted_n']for i in selected)/sum(by[i]['timings']['predicted_ms']for i in selected),3),
                keys={i[2]:measured[i]['success']for i in selected})
    output['direct_pairs']=paired
    groups=read(ROOT_RUN/'forks.json')
    output['branches']={}
    for status,ids in groups['groups'].items():
        keys=[key for key in groups['forks'] if key in ids and key in fresh]
        info={}
        for mode,k in [('draft',8),('fix',8),('redo',8),('redo',12)]:
            samples=[measured[mode,k,key] for key in keys]
            info[mode+str(k)]=dict(n=len(samples),keys=keys,successes=[r['key']for r in samples if r['success']],
               accepted_incorrect=[r['key']for r in samples if not r['success'] and r['check']=='pass'],
               rejected_correct=[r['key']for r in samples if r['success'] and r['check']=='reject'],
               duration_increment=sum(r['elapsed']for r in samples))
        output['branches'][status]=info
    output['failed_checks']=[{'id':uid(by[i]),'mode':i[0],'width':i[1],'key':i[2],'decision':r['check'],'grade':r['success']}for i,r in measured.items()
        if (r['check']=='pass' and not r['success']) or (r['check']=='reject' and r['success'])]
    output['long_selection']=longer(by,{i:r['success']for i,r in measured.items()})
    save(OUT/'results.json',output)
    with (OUT/'paired.csv').open('w',encoding='utf8',newline='')as f:
        w=csv.writer(f);w.writerow(['project','domain','cohort']+[s for p in ROUTES for s in [p+' passed',p+' seconds',p+' route']])
        for key,t in JOBS.items():
            w.writerow([key,t['domain'],t['cohort']]+[v for p in ROUTES for v in (int(plan[key,p]['success']),round(plan[key,p]['elapsed'],3),plan[key,p]['decision'])])
    print(json.dumps(output['fresh'],indent=2))
    print('Additional reading',output['long_selection'])
if __name__=='__main__':
    import tempfile
    if sys.argv[1]=='progress':progress(scan())
    if sys.argv[1]=='final':analyze(export(sys.argv[3:]),sys.argv[2])
