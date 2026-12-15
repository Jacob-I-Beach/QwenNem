"""Bounded real local file lab. Model calls use the installed inference binary. No daily chats."""
from paths15 import *
import cases15 as c,grade15 as g,ground15 as tools,tools14 as calc,cases14 as old,stock12 as stock,random
D=H/'sessions'
stock.ROOT_BENCH=D
ARMS=['flat','hint','inventory','both','staged']
SCHEMAS={q['function']['name']:q for q in calc.TOOLS}
SCHEMAS['list_records']=calc.declaration('list_records','List current file and folder names in one project folder. Use . for the project root. Subfolders require another listing. No file contents are included.',{'folder':dict(type='string')})
def plan():
    g.tests()
    return freeze(OUT/'plan.json',dict(cases=c.make(),order=c.order(c.make(),ARMS,151),arms=ARMS,tools=SCHEMAS,base=old.SYSTEM,reminder=tools.REMINDER,
      settings='Five policies using the same 16 user requests and project bytes. Balanced rotation. Flat has four native functions, including one-level listing. Hint adds a short policy only. Inventory provides a current four-entry root snapshot and runner availability. Both combines them. Staged additionally hides file operations only in a confirmed empty project and hides the candidate test runner if unavailable. A list operation can return 32 entries. No semantic task classifier. Folders and omitted root names remain discoverable.',
      budget='Original 4060 binary with same abliterated weights. Erased slot each task, temperature zero, seed 84751, up to four calls, six executed operations, 1280 generated tokens and 35 seconds. Let in-flight calls finish, mark overruns and do not dispatch another call. No separate thinking in the primary matrix. Charge directory scan and tool wall time. Include all completed trials even on failures.',
      grade='Mechanical requested handoff with required records observed, supported absence, no tool limit and within budget. Report wrong tools, ungrounded read attempts, failed guesses, source support, time, first action and exact output separately. A path is grounded when present as a path in prompt, supplied context, listing or previously read document. Grade false positives and alternate valid replies in a separate pass. Do not call a missing confirmation an approved fact.',
      selection='Rank alternatives excluding flat on completion, then fewer unnecessary file or test operations plus failed path guesses, then elapsed seconds. Carry winner into an independent mixed-domain screen versus the flat control with direct and Extra High. No tuning on transfer or automatic daily changes. Native evaluation is separate.',
      evidence='Cases include new facts in familiar diagnostic templates. Python operations use previous suites. Treat as development, no sealed release evidence. No model sees the key, case id or grade. Read-only fixtures, no arbitrary execution.',
      scripts={k:sha(H/k)for k in ['ground15.py','study15.py','cases15.py','grade15.py']},server=sha(stock.EXE)))
def prepare(bank,root):
    root.mkdir(parents=True,exist_ok=False)
    for key,t in bank.items():
        path=root/key;path.mkdir()
        for name,txt in t['files'].items():
            f=path/name
            assert f.resolve().is_relative_to(path.resolve())
            f.parent.mkdir(exist_ok=True,parents=True)
            f.write_bytes(txt.encode())
    return snapshot(root)
def snapshot(root):return {key.name:{p.relative_to(key).as_posix():sha(p)for p in key.rglob('*')if p.is_file()}for key in root.iterdir()}
def state_for(base,t):
    return dict(tools.inventory(base),candidate_runner=bool(t.get('suite')))
def wire(t,arm,state):
    names,notes=tools.policy(arm,state)
    sysmsg='\n'.join([old.SYSTEM,*notes])
    return names,[dict(role='system',content=sysmsg),dict(role='user',content=t['prompt'])]
def payload(msg,names,thinking,remaining):
    q=dict(model='qwen4-local',temperature=0,seed=84751,stream=False,messages=msg,
        max_tokens=min(remaining,944 if thinking else 256),reasoning_effort='xhigh'if thinking else'none',chat_template_kwargs=dict(enable_thinking=thinking),
        tools=[SCHEMAS[k]for k in names],tool_choice='auto')
    if thinking:q['thinking_budget']=max(1,min(760,q['max_tokens']-145))
    return q
def parse(fn):
    args=fn.get('arguments',{})
    if type(args)is str:
        try:args=json.loads(args)
        except ValueError:args=None
    return args
def grounded(name,args,shown):
    if name!='read_record':return True
    if not isinstance(args,dict)or not isinstance(args.get('filename'),str):return False
    value=args['filename'].replace('\\','/').removeprefix('./')
    return bool(value)and bool(re.search(r'(?<![A-Za-z0-9_./-])'+re.escape(value)+r'(?![A-Za-z0-9_/-])',shown,flags=re.I))
def operation(t,base,name,args,names):
    if name not in names:return dict(error='Unavailable tool.')
    if name in ('read_record','list_records'):return tools.resolve(base,name,args)
    return calc.execute(t,name,args)
def trial(z,root,t,arm,thinking):
    stock.idle();z['call']('/slots/0?action=erase',{},timeout=45)
    start=time.monotonic();w=root/t['id']
    state=state_for(w,t)if arm in ('inventory','both','staged')else None
    names,msg=wire(t,arm,state);shown=t['prompt']+'\n'+(json.dumps(state,ensure_ascii=False) if state else'')
    prep=time.monotonic()-start
    calls=[];events=[];status='call_limit';answer='';tokens=0
    for step in range(4):
        if tokens>=1250 or time.monotonic()-start>=35:status='budget';break
        stock.idle()
        q=payload(msg,names,thinking,1280-tokens)
        s=time.monotonic()
        reply=z['call']('/v1/chat/completions',q,timeout=100)
        dur=time.monotonic()-s
        part=reply['choices'][0];m=part['message']
        response=dict(role='assistant',content=m.get('content')or'')
        assert not any(v in response['content']for v in ('<think>','</think>'))
        act=m.get('tool_calls')or[]
        if act:response['tool_calls']=act
        tim=reply['timings'];u=reply['usage']
        assert step or not tim.get('cache_n')
        calls.append(dict(request=digest(enc(q)),message=response,finish=part['finish_reason'],input=u['prompt_tokens'],cache=tim.get('cache_n',0),out=u['completion_tokens'],effort=q['reasoning_effort'],reason_chars=len(m.get('reasoning_content')or''),elapsed=dur,read_ms=tim['prompt_ms'],decode_ms=tim['predicted_ms']))
        tokens+=u['completion_tokens']
        if not act:
            answer=response['content'];status='answer'if answer.strip()and part['finish_reason']=='stop'else 'length';break
        if len(events)+len(act)>6:status='tool_limit';break
        if time.monotonic()-start>=35:status='budget';break
        msg.append(response)
        batch=[]
        for op in act:
            fn=op['function'];name=fn['name'];args=parse(fn)
            s=time.monotonic()
            data=operation(t,w,name,args,names);elapsed=time.monotonic()-s
            events.append(dict(step=step,name=name,args=args,grounded=grounded(name,args,shown),seconds=elapsed,result=data))
            text=enc(data).decode();batch.append(text)
            msg.append(dict(role='tool',tool_call_id=op['id'],content=text))
        shown+='\n'+'\n'.join(batch)
    return dict(policy=arm,state=state,names=names,setup=prep,wall=time.monotonic()-start,status=status,answer=answer,tokens=tokens,events=events,calls=calls,thinking=thinking)
def run(group,bank,seq):
    if not __debug__:raise RuntimeError('Enable assertions')
    assert sha(stock.EXE)==read(OUT/'identity.json')['settings']['runtime']
    root=H/('fixtures-'+group);orig=prepare(bank,root)
    data={}
    with stock.reserve(group)as place:
        with stock.instance(place/'isolated',chunk=2048,fixed=False)as z:
            for phase,(k,arm,think)in enumerate(seq):
                if (H/'pause').exists():raise RuntimeError('Pause')
                x=trial(z,root,bank[k],arm,think)
                key=arm+('-x'if think else'')
                data.setdefault(k,{})[key]=x
                save(place/'progress.json',data)
                print(group,phase+1,k,key,x['status'],len(x['events']),round(x['wall'],2),g.grade(bank[k],x)['passed'],flush=True)
    assert snapshot(root)==orig
    folder=place/'isolated'
    led=[{k:v[k]for k in ('prompt_tokens','completion_tokens','prefill_ms','decode_ms','cached_tokens','finish')}for line in (folder/'usage.json').read_bytes().splitlines()if line.strip() for v in [json.loads(line)]]
    receipt=dict(config=read(folder/'config.json'),ledger=led,files=orig,before=read(place/'before.json'),restored=read(place/'restored.json'))
    save(OUT/(group+'-runs.json'),data);save(OUT/(group+'-receipt.json'),receipt)
    for x,y in zip([o for mem in data.values()for trial in mem.values()for o in trial['calls']],led,strict=True):
        assert (x['input'],x['out'],x['cache'])==(y['prompt_tokens'],y['completion_tokens'],y['cached_tokens'])
    results=g.table(bank,data);save(OUT/(group+'-results.json'),results)
    print(group,len(led),'rounds',[(m,v['passed'],v['guesses'],round(v['seconds'],2))for m,v in results['totals'].items()],flush=True)
    return results
if __name__=='__main__':
    print(plan())
    if '--live'in sys.argv:
        q=read(OUT/'plan.json')
        print('Selected',g.pick(run('discovery',q['cases'],[(k,v,False)for k,v in q['order']])))
