"""Paired high/max teacher audition on a synthetic bank. No private inputs. Per-request upper charge reservations."""
from tasks28 import *
import hosted27 as api,threading,concurrent.futures
models=['deepseek-v4-pro','deepseek-flash']
prices={'deepseek-v4-pro':(1.32,.044,3.96),'deepseek-flash':(.30,.006,1.20)}
MAXIMUM=4.85;token_cap=2304
root=H/'hosted'
mutex=threading.Lock()
def design():
    return freeze(OUT/'teacher-plan.json',dict(bank=digest_job(),prices=prices,cap=token_cap,total_cap=5,
       code=sha(H/'audition28.py'),method='High and maximum reasoning on the same 80 synthetic questions with equal response limits. At most two model rounds, maximum five calls in first round. Both correct supported answers and shortest verified path. No trainer uses answers from a test fold. Never infer hidden capability from emitted prose.'))
def solve(job,send):
    log=[];events=[];end='unresolved';text=''
    msg=[user(job['prompt'])]
    for turn in range(2):
        reply=send(msg,job['tools'],turn);z=reply['choices'][0]
        a=z['message'];u=reply['usage'];ops=a.get('tool_calls')or[]
        log.append(dict(model=reply.get('model'),prompt=u['prompt_tokens'],hit=u.get('prompt_cache_hit_tokens',0),output=u['completion_tokens'],finish=z['finish_reason'],emitted_characters=len(a.get('reasoning_content')or'')))
        if not ops:
            end=z['finish_reason'];text=a.get('content')or'';break
        if turn or len(ops)>5 or z['finish_reason']!='tool_calls':end='unfinished';break
        msg.append({k:v for k,v in a.items()if k in ['content','reasoning_content','role','tool_calls']})
        for v in ops:
            op=v['function']['name'];args=v['function']['arguments']
            try:args=json.loads(args)if type(args)==str else args
            except ValueError:args=None
            data=dispatch(job['item'],op,args)
            events.append(dict(op=op,valid=data!='No matching record.',query=args.get('query','')if type(args)==dict else''))
            msg.append(dict(role='tool',content=data,tool_call_id=v['id']))
    return dict(id=job['id'],kind=job['kind'],requests=log,actions=events,text=text,end=end,**assess(job,events,text,end))
def run():
    design();pool=cases();root.mkdir(exist_ok=True);limit=root/'ledger.json'
    ledger=read(limit)if limit.exists()else[]
    auth=api.key()
    assert set(models)<={v['id']for v in api.send(auth,'/models')['data']}
    initial=api.balance(auth)['USD'];assert initial>0
    def trial(job):
        model,effort,key=job;out=root/model/effort/(key+'.json')
        if out.exists():return
        def send(msg,tt,turn):
            body=dict(model=model,messages=msg,tools=tt,thinking=dict(type='enabled'),max_tokens=token_cap,reasoning_effort=effort)
            cap=len(enc(body))+1200
            charge=(cap*prices[model][0]+token_cap*prices[model][2])*1.e-6
            with mutex:
                if sum(t['upper']for t in ledger)+charge>MAXIMUM:raise RuntimeError('Reached price guard')
                ledger.append(dict(model=model,effort=effort,key=key,turn=turn,upper=charge,cap=cap))
                save(limit,ledger)
            r=api.send(auth,'/chat/completions',body)
            assert r['usage']['prompt_tokens']<=cap and r['usage']['completion_tokens']<=token_cap
            return r
        z=solve(pool[key],send);save(out,z)
    try:
        ks=list(pool);random.Random(28).shuffle(ks)
        order=[(m,e,k)for i,k in enumerate(ks)for m,e in (list(itertools.product(models,['high','max']))[::(-1 if i%2 else 1)])]
        with concurrent.futures.ThreadPoolExecutor(max_workers=5)as q:
            for i,_ in enumerate(q.map(trial,order),1):
                if i%32==0:print(i,'of',len(order),now(),flush=True)
    finally:
        delta=initial-api.balance(auth)['USD']
        charges=root/'balance-checks.json';log=read(charges)if charges.exists()else[]
        log.append(dict(observed_delta=round(delta,8),upper=sum(t['upper']for t in ledger),requests=len(ledger)))
        save(charges,log);print(log[-1],flush=True)
def summary():
    design()
    trials={};total=0
    for m in models:
        for e in ('high','max'):
            d=[read(f)for f in sorted((root/m/e).glob('*.json'))]
            assert len(d)==80
            qs=[a for v in d for a in v['requests']]
            us={k:sum(q[k]for q in qs)for k in ['prompt','hit','output','emitted_characters']}
            cost=((us['prompt']-us['hit'])*prices[m][0]+us['hit']*prices[m][1]+us['output']*prices[m][2])/1e6
            total+=cost
            trials[m+'-'+e]=dict(model=m,effort=e,requests=len(qs),tokens=us,peak_estimate=cost,rows=[dict({k:y[k]for k in ['id','kind','clean','success','first_ok','target_reached','end']},ops=[t['op']for t in y['actions']],hash=digest(enc(y)))for y in d])
    checks=read(root/'balance-checks.json')
    save(OUT/'teacher-results.json',dict(trials=trials,ceiling=checks[-1]['upper'],observed=sum(z['observed_delta']for z in checks),peak_estimate=total,requests=checks[-1]['requests']))
    for a,x in trials.items():
        print(a,[(sum(y['success']for y in x['rows']if y['kind']==k),sum(y['clean']for y in x['rows']if y['kind']==k))for k in ('competing','missing')],round(x['peak_estimate'],4))
if __name__=='__main__':
    if '--hosted'in sys.argv:run();summary()
    elif '--summary'in sys.argv:summary()
    else:print(design())
