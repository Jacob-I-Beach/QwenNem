"""Isolated training captures and blind native rescoring. No writes to model or user profile."""
from paths16 import *
import subprocess,contextlib
import stock12 as st
EXE=H/'reader.exe'
STOCK=APP/'runtime/rustingstrata.exe'
D=H/'runs';st.ROOT_BENCH=D
def check():
    assert __debug__
    st.available()
    if (H/'pause').exists():raise RuntimeError('Pause requested')
    assert sha(EXE)==read(OUT/'reader-build.json')['digest']
    assert sha(STOCK)==read(O/'Qwen4-tool-discovery/identity.json')['settings']['runtime']
def kernel_dir(folder):
    path=folder/'local-cache'
    p=path/'rusting_strata';p.mkdir(exist_ok=False,parents=True)
    for f in (H.parent/'qop2/cache/rusting_strata').glob('*.cubin'):
        try:os.link(f,p/f.name)
        except OSError:shutil.copyfile(f,p/f.name)
    return path
def invoke(root,tag,items,*,features=False,observe=None,binding=None):
    check();st.idle()
    d=root/tag
    assert not d.exists();d.mkdir(parents=True)
    payload=dict(items=[{k:r[k]for k in ['id','messages','labels','tools','prefix']if k in r}for r in items],
        features=features,destination=str(d))
    save(d/'job.json',payload)
    env={k:v for k,v in os.environ.items()if not k.startswith(('STRATA_','LOCAL_ROUTER_','RS16_','CUDA_INJECTION','RS_PHASE'))}
    env.update(STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(kernel_dir(d)),
      STRATA_NO_UPDATE_CHECK='1',STRATA_EXPERT_MB='1600',RS16_JOB=str(d/'job.json'))
    env['PATH']=str(APP/'runtime')+os.pathsep+env['PATH']
    if observe if observe is not None else features:env['RS16_TAP']='1'
    if binding:env['RS16_OVERLAY']=str(binding)
    args=[str(EXE),'chat','--backend','cuda','--gpu','--model',str(st.MODEL),'--ctx','135168','--kv','q8',
        '--threads','8','--chunk','2048','--mtp','0','--fixed-experts','--think','false','--vram-margin','512','-n','8']
    started=time.perf_counter()
    print('Loading',tag,len(items),'probes',now(),flush=True)
    with (d/'backend.log').open('wb')as f:
        p=subprocess.Popen(args,cwd=d,env=env,stdout=f,stderr=f,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while p.poll() is None:
                try:p.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    st.idle()
                    if (H/'pause').exists():raise RuntimeError('Pause requested')
                    if time.perf_counter()-started>1800:raise TimeoutError(tag)
        finally:
            if p.poll()is None:p.terminate();p.wait(30)
    log=(d/'backend.log').read_text(encoding='utf8',errors='replace')
    if p.returncode:raise RuntimeError(log[-1350:])
    if binding:assert 'research tensor overlay:'in log
    record=read(d/'complete.json');assert record['count']==len(items)
    assert bool(record['width'])==features
    fields={x:sha(d/x)for x in ['head.bin','logits.jsonl','states.f32','complete.json']}
    proof=dict(at=now(),runtime=sha(EXE),input_hash=digest(enc(payload['items'])),files=fields,details=record,
       controller=sha(H/'lab16.py'),elapsed_s=time.perf_counter()-started,observed='RS16_TAP'in env,
       weights=sha(binding) if binding else None)
    save(d/'receipt.json',proof)
    print('Completed',tag,record,round(proof['elapsed_s'],3),flush=True);return d
def load(d):
    return [json.loads(line)for line in(d/'logits.jsonl').read_bytes().splitlines()]
def serve(root,name,binding=None,stock=False):
    check()
    assert not any(key.startswith('RS16_')for key in os.environ)
    st.EXE=STOCK if stock else EXE
    st.CACHE=kernel_dir(root/(name+'-cache'))
    @contextlib.contextmanager
    def go():
        if binding:os.environ['RS16_OVERLAY']=str(binding)
        try:
            with st.instance(root/name,chunk=2048,fixed=False)as s:yield s
        finally:os.environ.pop('RS16_OVERLAY',None)
        if binding:assert 'research tensor overlay:'in (root/name/'stderr.log').read_text(encoding='utf8',errors='replace')
    return go()
def smoke():
    prompts=['Return the letter B only.','A library currently has 71 returns. It received 13 yesterday. How many are present now? Reply only with digits.',
        'A job needs 7 more workers than a team of 16. A. 23 B. 9. Reply A or B only.',
        'The total is 54, including an earlier payment of 13. A. It is included B. It must be added. Reply A or B only.']
    return [dict(id='probe'+str(i),messages=[dict(role='user',content=x)],labels=['7','5']if i==1 else['A','B'])for i,x in enumerate(prompts)]
if __name__=='__main__':
    name=sys.argv[1]
    with st.reserve(name)as root:
        z=invoke(root,'instrumented',smoke(),features=True)
        a=invoke(root,'disabled',smoke())
        print('Probe equivalence',load(z)==load(a))
