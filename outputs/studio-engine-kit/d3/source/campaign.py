"""Isolated deployment comparison. No client, project or network tools are attached.
The production executable is byte-identical to the installed Studio release.
Only a private disposable first shard is writable in this experiment."""
from local import *
import tempfile,math,contextlib
import engine as runtime
import cases
def estimate(selection):
    with (selection/'side.q8').open('rb')as f:
        data=read(selection/'binding.json')['tensors']
        idx={k['name']:k for k in read(ASSESS)['rows']}
        for k,r in sorted(data.items(),key=lambda k:idx[k[0]]['byte_offset_in_shard']):
            item=idx[k]
            assert r['ty']==8==item['ggml_type'] and item['shard']==1 and r['span']==item['byte_span_including_padding']and r['dims']==item['shape_gguf']
            f.seek(r['offset'])
            buf=f.read(r['span'])
            assert len(buf)==r['span']
            yield k,item['byte_offset_in_shard'],buf
def change(path,folder,src,dst):
    assert folder.is_absolute()and folder.resolve()==folder and folder.parent==ROOT.resolve()and folder.name.startswith('lab-shards-')
    assert path==folder/model_files[0]and path.resolve()==path and path.stat().st_nlink==1
    assert not path.samefile(RIG/'models'/model_files[0])
    count=0
    with path.open('r+b')as shard:
        for before,after in zip(estimate(src),estimate(dst),strict=True):
            assert before[:2]==after[:2]and len(before[2])==len(after[2])
            start=after[1];shard.seek(start);assert shard.read(len(before[2]))==before[2]
            shard.seek(start);assert shard.write(after[2])==len(after[2])
            shard.seek(start);assert shard.read(len(after[2]))==after[2]
            count+=1
        shard.flush();os.fsync(shard.fileno())
    assert count==30
def event(key,store,body):
    p=store/'usage.json';n=len(p.read_bytes().splitlines())if p.exists()else 0
    raw,duration=runtime.ask(key,body)
    for _ in range(120):
        if p.exists()and len(p.read_bytes().splitlines())>n:break
        time.sleep(.025)
    log_rows=rows(p)
    assert len(log_rows)==n+1
    v=log_rows[-1]
    assert raw['usage']['prompt_tokens']==v['prompt_tokens'] and raw['usage']['completion_tokens']==v['completion_tokens']
    info={k:v[k]for k in ['prompt_tokens','cached_tokens','completion_tokens','finish','prefill_ms','decode_ms']}
    return raw['choices'][0],info
@contextlib.contextmanager
def serve(path,label):
    assert path.is_absolute()and path.parent.parent==ROOT
    old=runtime.study.recipe
    environment=runtime.launch.clean_env
    runtime.launch.clean_env=lambda:dict(environment(),STRATA_EXPERT_MB='1600')
    def recipe(*args):
        opts,dummy=old(*args)
        opts[opts.index('--model')+1]=str(path)
        opts[opts.index('--models-dir')+1]=str(path.parent)
        opts[opts.index('--mtp')+1]='0'
        opts[opts.index('--chunk')+1]='2048'
        opts+=['--fixed-experts']
        return opts,dummy.with_name('isolated-'+label+'.bin')
    runtime.study.recipe=recipe
    try:
        with runtime.active(ROOT/label)as (key,state,proc):
            yield lambda req:event(key,state,req)
    finally:runtime.study.recipe=old;runtime.launch.clean_env=environment

lookup={r['id']:r for r in cases.items}
def attempt(args,request):
    c=lookup[args['id']];order=args['order'];effort=args['effort']
    q=cases.body(c,order,effort)
    start=time.monotonic();left=q['max_tokens'];messages=q['messages'][:]
    acts=[];usage=[];text='';wires=[]
    for turn in range(3):
        if left<=32 or time.monotonic()-start>180:break
        halt()
        q=cases.body(c,order,effort,messages,left)
        wires.append(hashlib.sha256(json.dumps(q).encode()).hexdigest())
        reply,u=request(q);usage.append(u);left-=u['completion_tokens']
        msg=reply['message'];ops=msg.get('tool_calls') or []
        if not ops:
            text=(msg.get('content')or'').strip()
            break
        messages.append(msg)
        for op in ops:
            fn=op.get('function')or{};kv=fn.get('arguments')
            try:kv=json.loads(kv)if isinstance(kv,str)else kv
            except ValueError:kv=None
            info=cases.sources.get(c['family'],{})
            prop=info.get('field')
            code=kv.get(prop)if isinstance(kv,dict) and set(kv)=={prop}else None
            if not isinstance(code,str):code=None
            hit=bool(info and fn.get('name')==info['name'] and code in info['library'])
            content=info['library'][code] if hit else 'This entry is absent from this snapshot.'
            acts.append(dict(turn=turn,name=fn.get('name'),argument=code,hit=hit,result=content))
            messages.append(dict(role='tool',tool_call_id=op['id'],content=content))
    return dict(**args,ms=round((time.monotonic()-start)*1000),usage=usage,actions=acts,answer=text,wires=wires)
def verify_plan():
    from puzzles import test
    assert test()
    assert len(lookup)==32 and len(cases.schedule())==68
    for row in cases.schedule():
        case=lookup[row['id']]
        def fake(q):
            if case['read']and len(q['messages'])==1:
                a=cases.sources[case['family']]
                m={'tool_calls':[dict(id='call',function=dict(name=a['name'],arguments=json.dumps({a['field']:case['read']})))]}
            else:m={'content':'ok'}
            return dict(message=m),dict(completion_tokens=9)
        v=attempt(row,fake)
        assert v['answer']=='ok'and len(v['actions'])==int(bool(case['read'])) and all(x['hit']for x in v['actions'])
    basics()
    assert read(ROOT/'before.json')==read(D2/'before.json')
    require(runtime.app/'trial-engine/rustingstrata.exe',id1['release'])
    require(D2/'views/adaptive/side.q8',read(D2/'export.json')['adaptive']['total']['sha'])
    plan=cases.schedule_plan();dest=ROOT/'cases.json'
    if not dest.exists():write(dest,plan)
    assert read(dest)==plan
    pin=ROOT/'pin.json'
    args=dict(protocol=cases.signature(plan),files={n:sha(ROOT/n) for n in ('cases.py','puzzles.py','campaign.py')},clock=time.strftime('%Y-%m-%d %H:%M:%S'))
    if not pin.exists():write(pin,args)
    assert dict(read(pin),clock=args['clock'])==args
    print('frozen',args['protocol'],flush=True)
def run(which):
    verify_plan();runtime.clear()
    labels={'before':['frozen','base'],'after':['single','varied','restored']}[which]
    views=dict(base=zero,frozen=D2/'views/adaptive',single=EXPORTS/'single',varied=EXPORTS/'varied',restored=zero)
    if which=='after':
        for label in ('single','varied'):
            require(views[label]/'side.q8',read(ROOT/'exports.json')[label]['total']['sha'])
        assert read(ROOT/'control.json')['ok']
    needed=sum((RIG/'models'/name).stat().st_size for name in model_files)
    assert shutil.disk_usage(ROOT).free>needed+9*2**30
    token=ROOT/(which+'-run.json')
    assert not token.exists() and all(not (ROOT/k).exists()for k in labels)
    ledger=dict(engine=id1['release'],identity={},clock=time.strftime('%Y-%m-%d %H:%M:%S'))
    with tempfile.TemporaryDirectory(prefix='lab-shards-',dir=ROOT)as scratch:
        slot=Path(scratch).resolve()
        assert slot.parent==ROOT and slot.name.startswith('lab-shards-') and not list(slot.iterdir())
        for name in model_files:
            h=hashlib.sha256();halt()
            with (RIG/'models'/name).open('rb')as fr,(slot/name).open('xb')as fw:
                while b:=fr.read(8<<20):
                    h.update(b)
                    assert fw.write(b)==len(b)
            assert h.hexdigest()==id1['shards'][name];log('staged',name)
        path=slot/model_files[0];previous=zero
        for label in labels:
            view=views[label];assert read(view/'binding.json')==read(zero/'binding.json')
            change(path,slot,previous,view)
            previous=view
            first=sha(path)
            if label in ('base','restored'):assert first==id1['shards'][model_files[0]]
            elif label=='frozen':assert first==read(D2/'study-status.json')['first_hashes']['active']
            else:assert first!=id1['shards'][model_files[0]]
            ledger['identity'][label]=dict(first=first,view=sha(view/'side.q8'))
            write(token,ledger)
            steps=list(enumerate(cases.schedule(),1))
            if label=='single':steps=[(i,t)for i,t in steps if lookup[t['id']]['domain']=='Tools']
            if label=='restored':steps=steps[:6]
            folder=ROOT/label/'results';folder.mkdir(parents=True)
            with serve(path,label)as dispatch:
                for i,t in steps:
                    log('start',label,i,t['id'],t['effort'])
                    r=attempt(t,dispatch)
                    write(folder/('%03d.json'%i),r)
                    log('done',label,i,r['ms'],len(r['actions']),r['usage'][-1]['finish'])
            s=(ROOT/label/'Engine/engine.log').read_text('utf8',errors='replace')
            assert 'STRATA_EXPERT_MB=1600'in s and 'mtp 0 (flag)'in s
            time.sleep(2)
        ledger['second']=require(slot/model_files[1],id1['shards'][model_files[1]])
    ledger['removed']=not slot.exists()
    write(token,ledger)
    log('complete',which,ledger['removed'])
if __name__=='__main__':
    if sys.argv[1]=='check':verify_plan()
    else:run(sys.argv[1])
