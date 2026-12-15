"""Uses RustingStrata by Vasyl Trefilov. Only disposable profiles, loopback endpoints and synthetic prompts."""
from paths18 import *
import server18 as st,contextlib,subprocess
BIN=H/'study.exe'
STOCK=APP/'runtime/rustingstrata.exe'
D=H/'runs'
PROFILE='profile-qwen4exp-40x256-912.f32'
LINE=read(O/'Qwen4-shared-transfer/checkpoint.json')
def check():
    st.available()
    assert __debug__ and sha(BIN)==read(OUT/'study-build.json')['digest'] and sha(STOCK)==LINE['runtime']
    assert all((APP/'models'/f).stat().st_size==meta['bytes']for f,meta in LINE['shards'].items())
    assert not any(v.startswith(('Q18_','Q17_','RS16_','STRATA_TENSOR_OVERLAY','RS_PHASE'))for v in os.environ)
def kernels(p,name):
    d=p/'rusting_strata';d.mkdir(parents=True,exist_ok=False)
    for f in (H.parent/'qop2/cache/rusting_strata').glob('*.cubin'):
        try:os.link(f,d/f.name)
        except OSError:shutil.copyfile(f,d/f.name)
    if name:
        f=PRIOR/(name+'-set.f32')
        assert f.stat().st_size==41984
        shutil.copyfile(f,d/PROFILE)
    return p
def events(p,log='stderr.log'):
    data=[]
    for line in (p/log).read_text('utf8',errors='replace').splitlines():
        if not line.startswith('Q18'):continue
        parts=line.split()
        if parts[0]=='Q18PLACE':
            _,key,n,h,m,s=parts
            assert int(n)==int(m,16).bit_count() and len(m)==41*64
            data.append(dict(stage=key,n=int(n),hash=h,mask=m,swaps=int(s)))
        elif parts[0]=='Q18INIT':data.append(dict(stage='init',**json.loads(line.split(' ',1)[1])))
        elif parts[0]=='Q18BEGIN':
            _,reset,count,size,micros,swaps=parts
            data.append(dict(stage='reset',reset=bool(int(reset)),count=int(count),size=int(size),micros=int(micros),swaps=int(swaps)))
        elif parts[0]=='Q18LOGIT':data.append(dict(stage='logits',digest=parts[1],top=int(parts[2])))
        elif parts[0]=='Q18AUDIT':data.append(dict(stage='audit',size=int(parts[1])))
    return data
def seed(name):
    import struct
    x=struct.unpack('<10496f',(PRIOR/(name+'-set.f32')).read_bytes())
    assert set(x)=={0.,1.}and sum(x)==963
    return ''.join(format(sum(int(x[j+k])<<k for k in range(4)),'x')for j in range(0,len(x),4))
def probe(p,items,profile):
    check();st.idle();p.mkdir(parents=True)
    save(p/'job.json',dict(items=[{k:v for k,v in item.items() if k in ['id','messages','labels','prefix']}for item in items],folder=str(p)))
    env={k:v for k,v in os.environ.items()if not k.startswith(('STRATA_','Q17_','RS16_','CUDA_INJECTION','LOCAL_ROUTER_','RS_PHASE'))}
    env.update(STRATA_NO_UPDATE_CHECK='1',STRATA_EXPERT_MB='1600',Q18_JOB=str(p/'job.json'),STRATA_ADAPT_EVERY='0',STRATA_PREFILL_PROTECT='strict',
      STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(kernels(p/'cache',profile)))
    env['PATH']=str(APP/'runtime')+os.pathsep+env['PATH']
    cmd=[str(BIN),'chat','--backend','cuda','--gpu','--model',str(st.MODEL),'--ctx','135168','--kv','q8','--threads','8',
       '--chunk','2048','--mtp','1','--vram-margin','512','--think','false','-n','8']
    print('Instrument',p.name,len(items),profile,now(),flush=True)
    t=time.monotonic()
    with (p/'stderr.log').open('wb')as log:
        proc=subprocess.Popen(cmd,cwd=p,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while proc.poll()is None:
                try:proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    st.idle()
                    if time.monotonic()-t>1200:raise TimeoutError(p.name)
        finally:
            if proc.poll()is None:proc.terminate();proc.wait(20)
    if proc.returncode:raise RuntimeError((p/'stderr.log').read_text(encoding='utf8',errors='replace')[-1000:])
    ev=events(p)
    assert [x['stage']for x in ev]==['init','reset','before','audit','after','audit'],ev
    assert ev[2]['mask']==ev[4]['mask'] and ev[2]['hash']==ev[4]['hash'] and ev[3]==ev[5]
    rows=[json.loads(b) for b in (p/'measurements.jsonl').read_bytes().splitlines()]
    assert len(rows)==len(items)
    full=dict(meta=ev,profile=profile,elapsed=time.monotonic()-t,at=now(),inputs=sha(p/'job.json'),measured=sha(p/'measurements.jsonl'),binary=sha(BIN),data=rows)
    save(OUT/(p.name+'.json'),full)
    print('Finished',p.name,round(full['elapsed'],2),ev[2]['n'],ev[3]['size'],now(),flush=True)
    return full
