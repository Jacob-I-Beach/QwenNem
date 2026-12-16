"""Independent reruns admitting valid parallel searches with actual simulated receipts.
These cannot recover the tool arguments from truncated first-round runs and remain distinct observations."""
from audition27 import *
def run():
    items=records()
    initial=H/'audition';dest=initial/'parallel'
    # Draw the same 32 questions for each model, half private and half public. Hold out all evaluation questions.
    order=[f't{i:02d}{i%2}'for i in range(32)]
    freeze(OUT/'parallel-plan.json',dict(prior=sha(OUT/'audition-plan.json'),tasks=order,driver=sha(H/'parallel27.py'),design='Same questions per model. One group of up to five topic-specific calls is allowed. Execute every valid call. Distinguish finding the record, using it, and taking a shorter route. No retrospective relabel of the strict round. Each model also sees two records in reversed order for 16 new user corrections.'))
    k=api.key();budget=Budget();before=api.balance(k)['USD']
    def request(tag,body):
        cap=budget.book(tag,body)
        r=api.send(k,'/chat/completions',body)
        assert r['usage']['prompt_tokens']<=cap
        return r
    def one(params):
        model,key,stage=params;c=items[key]
        path=dest/model/stage/(key+'.json')
        if path.is_file():return
        t=c['target'];logs=[];seen=[];msg=full_prompt(c)
        if stage=='change':
            ix=1-t;first=int(key[1:3])//2%2
            msg+=history(NAMES[first],c['query'],c['records'][first])
            other=history(NAMES[1-first],c['query'],c['records'][1-first])
            other[0]['tool_calls'][0]['id']='f2';other[1]['tool_call_id']='f2'
            msg+=other+[answer(c['values'][t]),user('Change of plan. '+items[key[:3]+str(ix)]['question'])]
            t=ix
        solution='';completed=False
        for turn in range(1 if stage=='change'else 2):
            action=dict(model=model,messages=msg,max_tokens=1280,thinking=dict(type='enabled'),reasoning_effort='high')
            if stage=='tools':action['tools']=c['tools']
            r=request('p/'+model+'/'+key+'/'+stage+'/'+str(turn),action)
            m=r['choices'][0];out=m['message'];u=r['usage']
            logs.append(dict(model=r['model'],prompt=u['prompt_tokens'],output=u['completion_tokens'],cached=u.get('prompt_cache_hit_tokens',0),emitted_characters=len(out.get('reasoning_content')or''),finish=m['finish_reason']))
            calls=out.get('tool_calls')or[]
            if not calls:
                completed=m['finish_reason']=='stop'
                solution=out.get('content')or''
                break
            if turn or len(calls)>5:break
            msg.append({n:v for n,v in out.items()if n in ('role','content','tool_calls','reasoning_content')})
            for z in calls:
                args=z['function']['arguments'];name=z['function']['name'];good=False
                try:
                    args=json.loads(args)if isinstance(args,str)else args
                    data=call(c,name,args);good=True
                except (AssertionError,ValueError,TypeError,KeyError):data='No matching record.'
                seen.append(dict(name=name,valid=good,query=args.get('query','')if type(args)==dict else''))
                msg.append(dict(role='tool',tool_call_id=z['id'],content=data))
        found=stage=='change'or any(q['valid']and q['name']==NAMES[t]for q in seen)
        correct=completed and options(solution)==options(c['values'][t])
        save(path,dict(id=key,stage=stage,target=t,requests=logs,queries=seen,found=found,correct=correct,reply=solution,accepted=found and correct))
    try:
        jobs=[(m,i,stage) for stage in ['tools','change']for i in (order if stage=='tools'else order[:16]) for m in providers]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
            for i,_ in enumerate(pool.map(one,jobs),1):
                if i%16==0:print(i,'of',len(jobs),now(),flush=True)
    finally:
        after=api.balance(k)['USD']
        runs=read(initial/'cost.json')
        runs.append(dict(observed_change=round(before-after,7),ceiling_reserved=sum(r['reserved']for r in budget.rows),requests=len(budget.rows)))
        save(initial/'cost.json',runs)
        print('USD delta',runs[-1]['observed_change'],'reserved upper bound',runs[-1]['ceiling_reserved'],flush=True)
if __name__=='__main__':run()
