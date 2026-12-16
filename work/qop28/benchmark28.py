"""Same parser, source fixtures and effort in each weight arm. Only the model differs."""
from tasks28 import *
import runtime28 as rt
from eval27 import chat as complete
# Importing the prior driver sets a module global. Keep all trials in this study.
rt.st.ROOT_BENCH=RUN
def opts(s):return options(s)
def history_for(c,order):
    turns=[user(target(c,c['target']))]
    if order is not None:
        for step,j in enumerate([order,1-order]):
            op=NAMES[j];query=c['subject']+' '+c['field']
            data=dispatch(c,op,{'query':query})
            assert data==c['records'][j]
            addon=history(op,query,data)
            addon[0]['tool_calls'][0]['id']=addon[1]['tool_call_id']='seen'+str(step)
            turns+=addon
    return turns
def chat(z,messages,ops):
    # Use R3's audited body with a 96-token direct generation allowance. The service receives only
    # the user-visible history and tools. There is no programmatic override of the model's choice.
    return complete(z,messages,ops)
def attempt(z,c,mode,previous=None):
    k=c['id'];j=c['target']if mode!='change'else 1-c['target']
    fresh=mode!='change'
    if fresh:rt.srv.boundary(z,True)
    order=None
    if mode in ('target-first','target-last'):order=j if mode=='target-first'else 1-j
    raw=mode=='retention'
    if raw:
        msgs=[user(c['prompt'])]
    elif fresh:
        msgs=history_for(c,order)
    else:
        msgs=list(previous)+[user('Change of plan. '+target(c,j))]
    start=time.perf_counter();ops=[];requests=[];end='budget';reply=''
    for step in range(1 if raw else 3):
        v,q=chat(z,msgs,[]if raw else c['tools'])
        requests.append(q)
        actions=v.get('tool_calls')or[]
        if time.perf_counter()-start>60:end='deadline';break
        if not actions:
            end=q['stop'];reply=q['text'];msgs.append(answer(reply));break
        if q['stop']=='length'or raw:end='incomplete';break
        response=dict(role='assistant',content=q['text'],tool_calls=[]);msgs.append(response)
        for call in actions:
            name=call['function']['name'];args=call['function']['arguments']
            try:param=json.loads(args)if isinstance(args,str)else args
            except (ValueError,TypeError):param=None
            obs=dispatch(c,name,param)
            uid='run'+mode+str(len(ops))
            response['tool_calls'].append(dict(type='function',id=uid,function=dict(name=name,arguments=args if type(args)==str else json.dumps(args))))
            msgs.append(dict(role='tool',tool_call_id=uid,content=obs))
            ops.append(dict(name=name,arguments=param,receipt=obs,round=step,valid=obs in c['records']))
    spent=time.perf_counter()-start
    wanted=c['values'][j];other=c['values'][1-j]
    seen=raw or any(x['role']=='tool'and x['content']==c['records'][j]for x in msgs)
    supported=seen and end=='stop'
    exact=bool(supported and opts(reply)==opts(wanted))
    target_present=opts(wanted)in opts(reply)
    rival=bool(other and opts(other)in opts(reply))
    first=ops[0]['name']if ops else None
    return dict(id=k,mode=mode,requested=j,stop=end,first=first,received=seen,seconds=spent,actions=ops,calls=requests,
        exact=exact,direct=bool(exact and not ops),meaning=bool(supported and target_present and not rival),
        rival_only=rival and not target_present,first_right=bool(not raw and first==NAMES[j]),answer=reply),msgs
def batch(keys,bank,ret):
    trials=[]
    for k in keys:
        c=bank[k]
        for mode in (['target-last','target-first']if c['correct_last']else['target-first','target-last']):
            trials.append((c,mode))
        trials.append((c,'lookup'))
        if c['switch']:trials.append((c,'change'))
    for q in ret:trials.append((dict(id=q['id'],prompt=q['question'],target=0,values=[q['target'],''],records=[]),'retention'))
    return trials
def run_one(loc,tag,jobs):
    rows=[];prior=None
    with rt.use(loc,tag)as z:
        rt.srv.boundary(z,True);_,warm=chat(z,[user('Reply only with Ready.')],[])
        for i,(c,name)in enumerate(jobs):
            row,prior=attempt(z,c,name,prior);rows.append(row)
            save(loc/'partial.json',rows)
            if (i+1)%16==0:print(loc.name,i+1,len(jobs),'rows',round(sum(v['seconds']for v in rows),2),now(),flush=True)
    d=rt.srv.inspect(loc)
    calls=[warm]+[c for row in rows for c in row['calls']]
    assert len(calls)==len(d['records'])==len(d['usage'])
    for c,u in zip(calls,d['usage']):
        assert c['prompt']==u['prompt_tokens']and c['completion']==u['completion_tokens']
    masks={stage[k]['mask']for stage in d['records'] for k in ['before','after','prefilled']}
    assert len(masks)==1
    for item in d['records']:
        for k in ['before','after','prefilled']:item[k].pop('mask')
    checks=[json.loads(line[len('R28COUNTS '):])for line in (loc/'stderr.log').read_text('utf8',errors='replace').splitlines()if line.startswith('R28COUNTS ')]
    assert len(checks)==len(calls),(len(checks),len(calls))
    return dict(d,warm=warm,rows=rows,mask=masks.pop(),channel=checks)
def plan():
    z=read(OUT/'design.json');ts=read(OUT/'test-inputs.json')
    assert z['subjects']==sha(OUT/'test-inputs.json')
    assert len(set(k for x in z['cohorts']for k in x['subjects']))==64
    assert sum(len(batch(q['subjects'],ts['subjects'],ts['retention'][i::3])) for i,q in enumerate(z['cohorts']))==224
    return freeze(OUT/'scoring.json',dict(parent=sha(OUT/'design.json'),code=sha(H/'benchmark28.py'),runtime=sha(H/'runtime28.py'),
        prior=sha(PRE/'eval27.py'),grading='Immediate exact answers in both orders primary. Recovered exact, flexible value, opposing value, extra actions and live retrieval are secondary. Lookup requires correct evidence in the observation role. 60s, up to 3 calls per interactive turn and 96 tokens per model call. Responses on unassisted retention tasks have just one chance. No thinking or other reviewer. The separated parser is common to all studied conditions.'))
def identity():
    plan()
    from course27 import records
    jobs=[]
    for k in ['t000','t011','t201','t260']:
        c=records()[k];c['prompts']=[c['question'].split('. ',1)[1].replace(' Reply with just the value.','')]*2
        jobs.append((c,'lookup'))
    proof={}
    with rt.st.reserve('identity')as root:
        for name in ['r3','same']:
            data=run_one(root/name,name,jobs)
            proof[name]=dict(control=sha(rt.bind(name)),first=[v['logits']['digest']for v in data['records']],
              outcome=[digest(enc({k:v for k,v in x.items()if k!='seconds'}))for x in data['rows']],cached=[q['cached_tokens'] for q in data['usage']],
              mask=digest(data['mask'].encode()))
    eq=all(proof['r3'][n]==proof['same'][n]for n in ['first','cached','mask','outcome'])
    save(OUT/'parity.json',dict(matched=eq,proof=proof));print('Repeated',len(proof['r3']['first']),'equal',eq,flush=True)
    assert eq
def run():
    plan();assert read(OUT/'parity.json')['matched']
    x=read(OUT/'design.json');ts=read(OUT/'test-inputs.json')
    print('Lock',freeze(OUT/'transfer-lock.json',dict(test=sha(OUT/'scoring.json'),fit=sha(OUT/'fit.json'),provenance=sha(OUT/'parity.json'),
         exports={k:sha(OUT/f'exports/{k}.json')for k in ['same','upper','r4']})),flush=True)
    with rt.st.reserve('transfer')as root:
        for i,g in enumerate(x['cohorts']):
            jobs=batch(g['subjects'],ts['subjects'],ts['retention'][i::3])
            for tag in g['arms']:
                name=str(i)+tag
                dest=OUT/'transfer'/(name+'.json')
                if dest.exists():continue
                assert not (root/name).exists()
                save(dest,run_one(root/name,tag,jobs))
if __name__=='__main__':
    if '--identity'in sys.argv:identity()
    elif '--live'in sys.argv:run()
    else:print(plan())
