"""Isolated, fixed-expert SC117 trajectory measurements on the desktop."""
from local import *
import psutil,contextlib
def check():
    halt()
    for p in psutil.process_iter(['name']):
        if (p.info['name']or'').lower()in ('qwen studio.exe','rocketleague.exe','rustingstrata.exe','reader.exe','llama-server.exe'):raise RuntimeError('Competing instance')
def inputs():
    from design import plan
    data=read(ROOT/'plan.json')
    assert digest(data)==digest(plan(read(D1/'release/teaching.json')))
    return data['fit']+data['validation']
def submit(tag,items,tap=False,binding=None,parent=False):
    check();basics()
    config=read(ROOT/'build.json')
    binary=(D1 if parent else ROOT)/'reader.exe'
    require(binary,config['parent' if parent else 'binary'])
    loc=RUN/tag
    assert loc.resolve().parent==RUN.resolve()
    if (loc/'receipt.json').is_file():
        sig=read(loc/'receipt.json')
        assert sig['binary']==sha(binary) and sig['input']==digest(items)
        if binding:assert sig['view']==sha(binding/'side.q8')
        require(loc/'index.jsonl',sig['index'])
        return rows(loc/'index.jsonl')
    loc.mkdir(parents=True)
    write(loc/'tasks.json',dict(dir=str(loc),rows=items))
    scratch=loc/'cache/rusting_strata'
    scratch.mkdir(parents=True)
    for f in (D1/'mech/tapped/cache/rusting_strata').glob('*.cubin'):shutil.copy2(f,scratch/f.name)
    env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','PATHEXT','SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','TEMP','TMP','PROGRAMFILES','PROGRAMFILES(X86)','NUMBER_OF_PROCESSORS','PROCESSOR_ARCHITECTURE','PROGRAMDATA','USERNAME'}}
    env.update(STRATA_NVRTC=str(RIG/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(scratch.parent),STRATA_NO_UPDATE_CHECK='1',STRATA_EXPERT_MB='1600',RS27_JOB=str(loc/'tasks.json'),USERPROFILE=str(loc),LOCALAPPDATA=str(loc),HOME=str(loc))
    env['PATH']=str(RIG/'runtime')+os.pathsep+env['PATH']
    if tap:env['RS27_DEST']=str(loc)
    if binding:
        assert set(read(binding/'binding.json')['tensors'])==set(read(zero/'binding.json')['tensors'])
        env['RS16_OVERLAY']=str(binding/'binding.json')
    args=[str(binary),'chat','--backend','cuda','--gpu','--model',str(RIG/'models'/model_files[0]),'--ctx','135168','--kv','q8','--threads','8','--chunk','2048','--mtp','0','--fixed-experts','--think','false','--vram-margin','512','-n','8']
    log('start',tag,len(items))
    t=time.monotonic()
    with (loc/'engine.log').open('wb')as f:
        proc=subprocess.Popen(args,cwd=loc,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=f,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while proc.poll() is None:
                try:proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    halt()
                    if time.monotonic()-t>1200:raise TimeoutError(tag)
        finally:
            if proc.poll()is None:proc.terminate();proc.wait(10)
    s=(loc/'engine.log').read_text('utf8',errors='replace')
    if proc.returncode:raise RuntimeError(s[-765:])
    if binding:assert 'research tensor overlay: 30 validated bindings' in s
    r=rows(loc/'index.jsonl')
    assert len(r)==len(items)
    for a,b in zip(items,r):
        assert a['id']==b['id']
        assert len(b['spans'])==sum(v['role']=='assistant'for v in a['messages'])
        assert all(b['tokens'][i-1]==248069 and b['tokens'][j-1]==248046 for i,j in b['spans'])
        if a.get('d2_score'):
            expected=[(k,idx,b['tokens'][k])for idx,(i,j)in enumerate(b['spans'])for k in range(i,j)]
            assert [tuple(q[:3])for q in b['positions']]==expected
    tokens=sum(len(v['tokens'])for v in r)
    if tap:
        for layer in (31,35,39):
            assert (loc/f'x{layer}.f32').stat().st_size==tokens*8192*4
    sig=dict(tag=tag,binary=sha(binary),index=sha(loc/'index.jsonl'),input=digest(items),view=sha(binding/'side.q8') if binding else None,rows=len(r),tokens=tokens,targets=sum(j-i for v in r for i,j in v['spans']),seconds=round(time.monotonic()-t,3))
    write(loc/'receipt.json',sig);log('done',tag,sig['seconds'],sig['targets'])
    return r
def initial():
    base=inputs()
    tapped=submit('boundary',base,tap=True,parent=True)
    assert tapped[:12]==rows(D1/'mech/examples/index.jsonl')
    cases=[dict(r,d2_score=True)for r in base]
    b=submit('original',cases)
    zeroed=submit('zero',cases,binding=zero)
    assert all(r['tokens']==v['tokens']and r['spans']==v['spans']for r,v in zip(b,tapped))
    assert b==zeroed and sha(RUN/'zero/index.jsonl')==sha(RUN/'original/index.jsonl')
    log('zero byte control passed',len(b))
def later():
    b=rows(RUN/'original/index.jsonl')
    x=[dict(r,d2_score=True)for r in inputs()]
    for tag in ['fixed','adaptive','reverse','restored']:
        trial=submit(tag,x,binding=None if tag=='restored'else EXPORTS/tag)
        assert all((u['tokens'],u['spans'])==(v['tokens'],v['spans'])for u,v in zip(b,trial))
        if tag=='restored':assert b==trial and sha(RUN/'original/index.jsonl')==sha(RUN/'restored/index.jsonl')
        elif tag!='fixed':assert any(u['positions']!=v['positions']for u,v in zip(b,trial))
    log('native score rollback passed')
if __name__=='__main__':{'before':initial,'after':later}[sys.argv[1]]()
