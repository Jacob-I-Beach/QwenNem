"""Isolated deployment comparison. No client, project or network tools are attached.
The production executable is byte-identical to the installed Studio release.
Only a private disposable first shard is writable in this experiment."""
from local import *
import tempfile,math,contextlib
import engine as runtime
import projects,grader
def basic_checks():
    basics()
    assert digest(projects.plan())==digest(read(ROOT/'projects.json'))=='7ef0f476d44e282614a712959584f9b252edccb3402fe63eb5cf5c6459477c31'
    assert grader.test()
    assert sha(runtime.app/'trial-engine/rustingstrata.exe')==id1['release']
    assert len(projects.schedule())==56
def ready():
    basic_checks()
    assert sha(RUN/'zero/index.jsonl')==sha(RUN/'original/index.jsonl')==sha(RUN/'restored/index.jsonl')
    assert sha(RUN/'adaptive/index.jsonl')!=sha(RUN/'original/index.jsonl')
    export=read(ROOT/'export.json')
    active=export['adaptive']['total']
    assert 0<active['relative']<.02 and active['dot']>0
    assert active['sha']==sha(EXPORTS/'adaptive/side.q8')
    assert read(EXPORTS/'adaptive/binding.json')==read(zero/'binding.json')
    assert read(ROOT/'step.json')['preflight_step_positive']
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
def trial(c,mode,fn):
    start=time.monotonic();charges=[];calls=[];budget=4096;summary='';generated='';reply='';first_id=''
    if mode=='brief':
        plan=projects.request(c,'card')
        response,u=fn(plan)
        charges.append(u);budget-=u['completion_tokens']
        generated=(response.get('message',{}).get('content') or '').strip()
        if not response['message'].get('tool_calls')and u['finish']=='stop' and 0<len(generated)<=500:
            summary=generated
    dialog=[dict(role='user',content=projects.jobtext(c,summary))]
    for turn in range(3):
        halt()
        if time.monotonic()-start>=180 or budget<=32:break
        req=projects.request(c,'answer',messages=dialog,limit=budget)
        if not first_id:first_id=digest(req)
        ch,u=fn(req);charges.append(u);budget-=u['completion_tokens']
        msg=ch['message'];actions=msg.get('tool_calls',[])
        if not actions:
            reply=(msg.get('content')or'').strip()
            break
        dialog.append(msg)
        for op in actions:
            f=op.get('function')or{};args=f.get('arguments')
            try:args=json.loads(args)if isinstance(args,str)else args
            except ValueError:args={}
            code=args['id'] if isinstance(args,dict)and set(args)=={'id'} and isinstance(args['id'],str)else None
            valid=c['area']=='Authority'and f.get('name')=='read_notice'and code in projects.CAT
            calls.append(dict(action=f.get('name'),id=code,hit=valid))
            dialog.append(dict(role='tool',tool_call_id=op['id'],content=projects.CAT[code] if valid else 'No such record. Check the stated ID.'))
    seconds=time.monotonic()-start
    r=dict(id=c['id'],family=c['family'],area=c['area'],mode=mode,ms=round(seconds*1000),brief=generated,applied=bool(summary),request=first_id,usage=charges,actions=calls,answer=reply)
    if c['area']=='Database':r['tests']=grader.suite(c['id'],reply)
    return r
def render(r):
    return (r['brief'],r['applied'],r['answer'],r['actions'],[(u['prompt_tokens'],u['completion_tokens'],u['finish'])for u in r['usage']])
def exercise():
    def mock(c):
        def send(body):
            msg={'content':'Find the current signed record.' if body['reasoning_effort']=='none'else 'Done.'}
            if len(body['messages'])==1 and c['lookup']and body['reasoning_effort']=='high':
                msg.update(tool_calls=[dict(id='a',function=dict(name='read_notice',arguments=json.dumps({'id':c['lookup']})))])
            return {'message':msg},dict(prompt_tokens=80,completion_tokens=12,finish='tool_calls'if msg.get('tool_calls')else'stop')
        return send
    for c in projects.spec:
        for mode in ['direct','brief']:
            r=trial(c,mode,mock(c))
            assert r['applied']==(mode=='brief') and len(r['actions'])==bool(c['lookup'])
            assert len(r['usage'])==1+bool(c['lookup'])+(mode=='brief') and r['answer']=='Done.'
    print('56 offline route checks OK')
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
def drive(folder,label,passes):
    path=folder/model_files[0]
    questions={r['id']:r for r in projects.spec}
    target=ROOT/label/'results';target.mkdir(parents=True,exist_ok=True)
    with serve(path,label)as fn:
        for idx,(k,mode)in enumerate(projects.schedule()[:passes],1):
            log('start',idx,k,mode,label)
            rec=trial(questions[k],mode,fn)
            write(target/('%02d.json'%idx),rec)
            log('end',idx,k,mode,label,rec['ms'],len(rec['actions']),rec['usage'][-1]['finish'])
        if passes==56:
            import roll
            val=read(ROOT/'roll-plan.json')
            assert val==roll.plan(read(ROOT/'plan.json')['validation'])
            for row in val['rows']:
                for effort in ('none','high'):
                    halt()
                    result=roll.one(row,effort,val['lookup'],fn)
                    write(ROOT/label/'checks'/(row['id']+'-'+effort+'.json'),result)
                    log('closed',label,row['id'],effort,result['match'],result['elapsed_ms'])
    logfile=(ROOT/label/'Engine/engine.log').read_text('utf8',errors='ignore')
    assert 'STRATA_EXPERT_MB=1600' in logfile and 'mtp 0 (flag)'in logfile
    time.sleep(2)
def run(label):
    ready()
    runtime.clear()
    wanted=sum((RIG/'models'/n).stat().st_size for n in model_files)
    assert shutil.disk_usage(ROOT).free>wanted+12*2**30
    ledger=dict(engine=id1['release'],order=projects.schedule(),rollback_count=6,first_hashes={})
    if any((ROOT/(label+n)).exists()for n in ('base','active','back')):raise ValueError('Use a fresh campaign')
    with tempfile.TemporaryDirectory(prefix='lab-shards-',dir=ROOT)as scratch:
        folder=Path(scratch).resolve()
        assert folder.parent==ROOT.resolve()and folder.name.startswith('lab-shards-')and not any(folder.iterdir())
        for name in model_files:
            halt()
            h=hashlib.sha256()
            with (RIG/'models'/name).open('rb')as src,(folder/name).open('xb')as dest:
                while b:=src.read(16<<20):
                    h.update(b);assert dest.write(b)==len(b)
            assert h.hexdigest()==id1['shards'][name]
            log('staged',name)
        first=folder/model_files[0]
        ledger['first_hashes']['base']=require(first,id1['shards'][model_files[0]])
        write(ROOT/(label+'-status.json'),ledger)
        drive(folder,label+'base',56)
        change(first,folder,zero,EXPORTS/'adaptive')
        ledger['first_hashes']['active']=sha(first)
        assert ledger['first_hashes']['active']!=ledger['first_hashes']['base']
        write(ROOT/(label+'-status.json'),ledger)
        drive(folder,label+'active',56)
        change(first,folder,EXPORTS/'adaptive',zero)
        ledger['first_hashes']['back']=require(first,id1['shards'][model_files[0]])
        ledger['second_hash']=require(folder/model_files[1],id1['shards'][model_files[1]])
        write(ROOT/(label+'-status.json'),ledger)
        drive(folder,label+'back',6)
        ledger['same']=[render(read(ROOT/(label+'base')/'results'/('%02d.json'%i)))==render(read(ROOT/(label+'back')/'results'/('%02d.json'%i)))for i in range(1,7)]
        assert folder.parent==ROOT.resolve()and folder.name.startswith('lab-shards-')
    ledger['removed']=not folder.exists()
    write(ROOT/(label+'-status.json'),ledger)
    log('rollback',ledger['same'],ledger['removed'])
if __name__=='__main__':
    if sys.argv[1]=='check':basic_checks();exercise()
    else:run(sys.argv[1])
