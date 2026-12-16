"""Use only isolated synthetic sessions on the unchanged two-shard SC117 deployment."""
from base28 import *
import contextlib
import native26
import service19 as srv
st=srv.st;st.ROOT_BENCH=RUN
BIN=H/'r4.exe'
def check():
    assert __debug__ and sha(BIN)==read(OUT/'r4-build.json')['digest']
    native26.check()
def capture(root,job,rows,trace=True,binding=None):
    st.idle();check()
    loc=root/job;loc.mkdir(parents=True,exist_ok=False)
    save(loc/'tasks.json',dict(rows=rows,dir=str(loc)))
    env={k:v for k,v in os.environ.items()if not k.startswith(('STRATA_','LOCAL_ROUTER_','RS16_','RS27_','RS28_','CUDA_INJECTION','RS_PHASE','Q18_','DEEPSEEK'))}
    env.update(STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(native26.lab16.kernel_dir(loc)),
        STRATA_NO_UPDATE_CHECK='1',STRATA_EXPERT_MB='1600',RS27_JOB=str(loc/'tasks.json'))
    if binding is not None:env['RS16_OVERLAY']=str(binding)
    if trace:env['RS27_DEST']=str(loc)
    if trace and job=='on':env['RS28_FULL']='1'
    env['PATH']=str(APP/'runtime')+os.pathsep+env['PATH']
    args=[str(BIN),'chat','--backend','cuda','--gpu','--model',str(st.MODEL),'--ctx','135168','--kv','q8',
        '--threads','8','--chunk','2048','--mtp','0','--fixed-experts','--think','false','--vram-margin','512','-n','8']
    t=time.perf_counter();print('Recording',job,len(rows),now(),flush=True)
    with (loc/'backend.log').open('wb')as f:
        p=subprocess.Popen(args,cwd=loc,env=env,stdout=f,stderr=f,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while p.poll()is None:
                try:p.wait(2)
                except subprocess.TimeoutExpired:
                    st.idle()
                    if time.perf_counter()-t>2400:raise TimeoutError(job)
        finally:
            if p.poll()is None:p.terminate();p.wait(30)
    if p.returncode:raise RuntimeError((loc/'backend.log').read_text('utf8',errors='replace')[-850:])
    if binding:assert 'research tensor overlay: 9 validated bindings' in (loc/'backend.log').read_text('utf8',errors='replace')
    data=base26.load(loc/'index.jsonl');assert len(rows)==len(data)
    n=sum(len(x['tokens'])for x in data);supervised=0
    for v,x in zip(data,rows):
        assert v['id']==x['id']
        assert len(v['spans'])==sum(m['role']=='assistant'for m in x['messages'])
        for a,b in v['spans']:
            assert a<b and a>0 and b<=len(v['tokens'])and v['tokens'][b-1]==248046,v['tokens'][b-1]
            supervised+=b-a
    hashes={}
    if trace:
        for i in ([35,36,37,38,39]if job=='on'else [35]):
            path=loc/f'x{i}.f32';assert path.stat().st_size==n*8192*4,(path.stat().st_size,n)
            hashes[str(i)]=sha(path)
    report=dict(n=len(rows),tokens=n,supervised=supervised,wall=time.perf_counter()-t,
        data=digest(enc(rows)),index=sha(loc/'index.jsonl'),captures=hashes,engine=sha(BIN))
    print(job,len(rows),n,supervised,round(report['wall'],2),now(),flush=True)
    save(loc/'receipt.json',report);return report
def examples():
    from course27 import tools,history,answer,user
    return [dict(id='p0',probe=True,messages=[user('In the ticket S-638 the final digit has to be transcribed by itself. Reply with that one digit.')]),
        dict(id='p1',tools=tools(),messages=[user('Lake theater. What time did I put in my personal schedule? Return just the time.')]+history('search_notes','lake schedule','Calendar. The plan is for 18:12.')+[answer('18:12')]),
        dict(id='p2',probe=True,tools=tools(True),messages=[user('Which gallery is showing Crow in the Rail Arts catalog online? Cite the record.')]),
        dict(id='p3',tools=tools(),messages=[user('Find which porter is on my dispatch note.')]+history('search_notes','dispatch note','Confirmed assignment. Tea Ray is on dispatch.')+[answer('Tea Ray'),user('What was their first name again?'),answer('Tea')])]
def smoke():
    rows=examples()
    assert st.api(st.PUBLIC,'/tokenize',dict(content='<|im_end|>',add_special=False))['tokens']==[248046]
    with st.reserve('calibration')as p:
        on=capture(p,'on',rows);off=capture(p,'off',rows,False)
        assert on['index']==off['index']
        save(OUT/'capture-check.json',dict(on=on,off=off,equal=True))
def bind(name):
    if name=='base':return None
    if name=='r3':
        ref=PRE/'variants/complete/binding.json'
        x=read(OLD/'exports/complete.json')
        assert sha(ref)==x['binding'] and sha(ref.parent/'weights.q8')==x['file']
        return ref
    fol=H/'variants'/name
    m=read(OUT/'exports'/(name+'.json'))
    assert sha(fol/'weights.q8')==m['file']and sha(fol/'binding.json')==m['binding']
    return fol/'binding.json'
@contextlib.contextmanager
def use(path,tag,adaptive=False,split=True):
    check();q=bind(tag);previous=st.instance
    def inst(*a,**kw):
        st.EXE=BIN
        st.OPTIONS['RS28_COUNTS']='1'
        if split:st.OPTIONS['RS28_CHANNEL']='1'
        if q:st.OPTIONS['RS16_OVERLAY']=str(q)
        return previous(*a,**kw)
    st.instance=inst
    try:
        with srv.serve(path,'adaptive'if adaptive else'numbers')as z:
            log=(path/'stderr.log').read_text('utf8',errors='replace')
            size=9 if tag=='r3'else 15
            assert (f'research tensor overlay: {size} validated bindings' in log)==bool(q),log[-150:]
            z['config'].update(variant=tag,separate_channels=split,binding=sha(q)if q else None);save(path/'config.json',z['config'])
            yield z
    finally:st.instance=previous
if __name__=='__main__':smoke()
