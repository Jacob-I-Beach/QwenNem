"""Independent reconstruction. Standard library only. No inference, desktop or network required."""
from paths15 import *
import cases15 as c,grade15 as g,ground15 as ground,tools14 as ops,cases14 as base,breadth15 as b,interaction15 as ix,repair15 as rp,bridge15 as fix
def request(msg,toolset,think,remain):
    n=min(remain,944 if think else 256)
    r=dict(model='qwen4-local',temperature=0,seed=84751,stream=False,messages=msg,max_tokens=n,reasoning_effort='xhigh'if think else'none',chat_template_kwargs=dict(enable_thinking=think),tools=toolset,tool_choice='auto')
    if think:r['thinking_budget']=max(1,min(760,n-145))
    return digest(enc(r))
def check_one(row,t,root,mode,think,method,schemas,ledger):
    assert row['policy']==mode and row['thinking']==think
    w=root/t['id'];state=dict(ground.inventory(w),candidate_runner=bool(t.get('suite'))) if mode in ('inventory','both','staged','scoped')else None
    assert row['state']==state
    names,notes=ground.policy('staged'if mode=='scoped'else mode,state,ix.LIGHT if mode=='scoped'else ground.REMINDER)
    assert row['names']==names
    toolset=[rp.schema(schemas[k])if k=='calculate'and method=='declared'else schemas[k]for k in names]
    msg=[dict(role='system',content='\n'.join([base.SYSTEM,*notes])),dict(role='user',content=t['prompt'])]
    tokens=0;elapsed=row['setup'];j=0
    seen=t['prompt']+'\n'+(json.dumps(state,ensure_ascii=False)if state else'')
    for idx,call in enumerate(row['calls']):
        assert call['request']==request(msg,toolset,think,1280-tokens),(t['id'],mode,idx)
        entry=next(ledger)
        assert (call['input'],call['cache'],call['out'])==(entry['prompt_tokens'],entry['cached_tokens'],entry['completion_tokens'])
        assert abs(call['read_ms']-entry['prefill_ms'])<1 and abs(call['decode_ms']-entry['decode_ms'])<1
        if idx==0:assert call['cache']==0
        elapsed+=call['elapsed'];tokens+=call['out']
        m=call['message'];msg.append(m);new=[]
        for action in m.get('tool_calls',[]):
            if j==len(row['events'])and row['status']in ('tool_limit','budget'):break
            e=row['events'][j];j+=1
            a=action['function'];name=a['name'];args=a.get('arguments',{})
            if isinstance(args,str):
                try:args=json.loads(args)
                except ValueError:args=None
            assert e['name']==name and e['args']==args and e['step']==idx
            if name=='read_record':
                path=args.get('filename')if isinstance(args,dict)else None
                value=path.replace('\\','/').removeprefix('./')if isinstance(path,str)else''
                assert e['grounded']==(bool(value)and bool(re.search(r'(?<![A-Za-z0-9_./-])'+re.escape(value)+r'(?![A-Za-z0-9_/-])',seen,re.I)))
            if name not in names:v=dict(error='Unavailable tool.')
            elif name in ('read_record','list_records'):v=ground.resolve(w,name,args)
            else:v=ops.execute(t,name,args)
            if method:v=fix.adapt(method,w,name,args,v)
            assert enc(v)==enc(e['result']),(t['id'],e)
            content=enc(v).decode();new.append(content)
            msg.append(dict(role='tool',tool_call_id=action['id'],content=content))
            elapsed+=e['seconds']
        seen+='\n'+'\n'.join(new)
    assert elapsed<=row['wall']+.001 and j==len(row['events'])and tokens==row['tokens']
    if row['status']=='answer':assert row['answer']==msg[-1]['content']and msg[-1]['role']=='assistant'and call['finish']=='stop'
def verify_group(name):
    plan=read(OUT/'plan.json');schemas=plan['tools']
    ds=read(OUT/(name+'-runs.json'));rec=read(OUT/(name+'-receipt.json'))
    cfg=rec['config'];ident=read(OUT/'identity.json')['settings']
    assert cfg['engine']==ident['runtime']==plan['server']and cfg['ctx']==135168 and cfg['chunk']==2048 and not cfg['fixed']and cfg['kv']=='q8'
    for k in ('before','restored'):
        st=rec[k]['state'];assert st['model']=='qwen4-local'and not(st['unloaded'] or st['busy'] or st['loading'])
    if name=='discovery':
        cases=c.make();seq=[(k,m,False,None)for k,m in plan['order']]
        assert enc(cases)==enc(plan['cases'])and enc(c.order(cases,plan['arms'],151))==enc(plan['order'])
    if name=='breadth':
        cases=b.bank();d=read(OUT/'breadth-schedule.json');p=read(OUT/'breadth-plan.json')
        winner=g.pick(read(OUT/'discovery-results.json'))
        assert d['selected']==winner and p['cases']==cases
        assert d['order']==[[k,m.split('-')[0].replace('selected',winner),m.endswith('-x')]for k,m in p['order']]
        seq=[(k,m,think,None)for k,m,think in d['order']]
    if name=='repair':
        cases=rp.cases();seq=rp.jobs()
        assert enc(seq)==enc(read(OUT/'repair-plan.json')['seq'])
        assert fix.checks()==2124
    if name=='interaction':
        cases=ix.data();seq=[(k,m,False,None)for k,m in ix.order()]
        assert enc(ix.order())==enc(read(OUT/'interaction-plan.json')['order'])
    root=H/('fixtures-'+name)
    expected={k:{p:digest(s.encode())for p,s in t['files'].items()}for k,t in cases.items()}
    assert expected==rec['files']
    for k,v in expected.items():
        path=root/k
        assert path.is_dir() and {p.relative_to(path).as_posix():sha(p)for p in path.rglob('*')if p.is_file()}==v
    led=iter(rec['ledger'])
    for i,(k,m,th,method)in enumerate(seq):
        if name=='repair':
            a=ds[i];assert [a['key'],a['arm'],a['think'],a['mode']]==[k,m,th,method]
            row=a['attempt'];assert g.grade(cases[k],row)==a['grade']
        else:row=ds[k][m+('-x'if th else'')]
        check_one(row,cases[k],root,m,th,method,schemas,led)
    assert next(led,None)is None
    if name in ('discovery','breadth'):assert g.table(cases,ds)==read(OUT/(name+'-results.json'))
    if name=='interaction':
        for label,old in [('diagnostic',True),('transfer',False)]:
            assert g.table(cases,{k:z for k,z in ds.items()if (int(k)<60)==old})==read(OUT/'interaction-results.json')[label]
    print(name,len(seq),'trials',len(rec['ledger']),'model calls')
    return len(seq),len(rec['ledger'])
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    for name in sys.argv[1:]or ['discovery','breadth','repair','interaction']:verify_group(name)
