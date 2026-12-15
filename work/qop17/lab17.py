"""Run the isolated research executable only on the local stock 4060. Never read a private conversation."""
from paths17 import *
import server17 as st
import subprocess,contextlib
EXE=H/'experiment.exe';STOCK=APP/'runtime/rustingstrata.exe';D=H/'runs'
def check():
    st.available()
    assert __debug__ and sha(EXE)==read(OUT/'experiment-build.json')['digest']
    assert sha(STOCK)==read(PRIOR/'checkpoint.json')['runtime']
    assert not any('Q17_' in v or 'RS16_' in v or 'STRATA_TENSOR_OVERLAY' in v for v in os.environ)
def kernels(path):
    path.mkdir(parents=True,exist_ok=False)
    dst=path/'rusting_strata';dst.mkdir()
    for f in (H.parent/'qop2/cache/rusting_strata').glob('*.cubin'):
        try:os.link(f,dst/f.name)
        except OSError:shutil.copyfile(f,dst/f.name)
    return path
def experiment(root,tag,items,interventions=None):
    check();st.idle()
    p=root/tag;p.mkdir(exist_ok=False,parents=True)
    def messages():
        with (p/'patches.bin').open('xb')as f:
            for item in items:
                x={k:v for k,v in item.items()if k in ('id','messages','labels','lag','prefix')}
                ops=[]
                if interventions:
                    for op,block,key,payload in interventions(item):
                        assert len(payload)==16789*4
                        ops.append(dict(op=op,block=block,tag=key,sha=digest(payload)))
                        f.write(payload)
                yield dict(x,ops=ops)
    data=list(messages())
    job=dict(items=data,capture=interventions is None,folder=str(p))
    save(p/'job.json',job)
    log=p/'backend.log'
    env={k:v for k,v in os.environ.items()if not k.startswith(('STRATA_','Q17_','RS16_','CUDA_INJECTION','LOCAL_ROUTER_','RS_PHASE'))}
    env.update(STRATA_NO_UPDATE_CHECK='1',STRATA_EXPERT_MB='1600',Q17_JOB=str(p/'job.json'),
      STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(kernels(p/'cache')))
    env['PATH']=str(APP/'runtime')+os.pathsep+env['PATH']
    args=[str(EXE),'chat','--backend','cuda','--gpu','--model',str(st.MODEL),'--ctx','135168','--kv','q8','--threads','8',
       '--chunk','2048','--fixed-experts','--mtp','0','--vram-margin','512','--think','false','-n','8']
    s=time.perf_counter()
    print('Start',tag,len(data),'prompts',now(),flush=True)
    with log.open('wb')as f:
        proc=subprocess.Popen(args,cwd=p,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=f,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while proc.poll()is None:
                try:proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    st.idle()
                    if time.perf_counter()-s>1550:raise TimeoutError(tag)
        finally:
            if proc.poll()is None:proc.terminate();proc.wait(20)
    text=log.read_text('utf8',errors='replace')
    if proc.returncode:raise RuntimeError(text[-1300:])
    assert '980 of 10240 experts on the GPU' in text
    meta=read(p/'done.json');assert meta['prefixes']==len(data)
    hashes={n:sha(p/n)for n in ('results.jsonl','taps.bin','patches.bin')}
    receipt=dict(elapsed=time.perf_counter()-s,at=now(),runtime=sha(EXE),input_hash=digest(enc(data)),details=meta,hashes=hashes)
    save(p/'receipt.json',receipt)
    print(tag,meta['positions'],'positions',round(receipt['elapsed'],2),flush=True)
    # Only remove this call's scratch staging file after its digest has been saved.
    staged=p/'patches.bin'
    if staged.stat().st_size>0:
        assert staged.resolve()==staged and staged.resolve().is_relative_to(D.resolve())and not staged.is_symlink()
        staged.unlink()
    return result(p)
def result(p):
    return [json.loads(b)for b in (p/'results.jsonl').read_bytes().splitlines()if b.strip()]
@contextlib.contextmanager
def serve(p,fixed,mtp,original=False):
    check();st.idle()
    st.EXE=STOCK if original else EXE
    st.CACHE=kernels(p.parent/(p.name+'-cache'))
    if not original:os.environ['Q17_PLACEMENT']='1'
    try:
        if mtp==0 and not original:os.environ['Q17_NODRAFT']='1'
        with st.instance(p,chunk=2048,fixed=fixed,capacity=None,mtp=1 if not original else mtp)as z:
            z['config']['draft_active']=bool(mtp)
            save(p/'config.json',z['config'])
            yield z
    finally:
        os.environ.pop('Q17_PLACEMENT',None)
        os.environ.pop('Q17_NODRAFT',None)
def placements(p):
    ev=[]
    for text in (p/'stderr.log').read_text('utf8',errors='replace').splitlines():
        if 'Q17PLACEMENT 'in text:
            label,count,code,slots=text.split('Q17PLACEMENT ')[-1].split()
            assert int(slots,16).bit_count()==int(count)
            ev.append(dict(point=label,n=int(count),slot_hash=code,mask=slots))
    return ev
def ask(z,item):
    st.idle()
    z['call']('/slots/0?action=erase',{},timeout=45)
    q=dict(model='qwen4-local',temperature=0,seed=84751,max_tokens=item.get('limit',64),messages=item['messages'],stream=False,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
    start=time.perf_counter()
    r=z['call']('/v1/chat/completions',q,timeout=105)
    sec=time.perf_counter()-start
    m=r['choices'][0];s=m['message'].get('content')or''
    u=r['usage'];tim=r['timings']
    assert not tim.get('cache_n',0)and '<think>'not in s and not m['message'].get('reasoning_content')
    return dict(id=item['id'],request=digest(enc(q)),text=s,reply=digest(s.encode()),n=u['prompt_tokens'],out=u['completion_tokens'],stop=m['finish_reason'],
         wall=sec,read=tim['prompt_ms']*.001,write=tim['predicted_ms']*.001)
def logs(p,rr,release=False):
    ledger=[{k:q[k]for k in ('prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish')}for line in(p/'usage.json').read_bytes().splitlines()if line.strip()for q in [json.loads(line)]]
    records=placements(p)
    assert len(records)==(0 if release else len(rr)*3)
    for j,(r,l)in enumerate(zip(rr,ledger,strict=True)):
        assert (r['n'],r['out'],0)==(l['prompt_tokens'],l['completion_tokens'],l['cached_tokens'])
        if not release:
            a,b,c=records[j*3:j*3+3]
            assert [a['point'],b['point'],c['point']]==['before','prefilled','after']
            r.update(before=a,ready=b,end=c)
    return dict(config=read(p/'config.json'),rows=rr,ledger=ledger)
