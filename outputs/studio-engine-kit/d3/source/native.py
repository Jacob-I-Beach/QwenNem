"""Isolated, fixed-expert SC117 trajectory measurements on the desktop."""
from local import *
import psutil,contextlib
def check():
    halt()
    for p in psutil.process_iter(['name']):
        if (p.info['name']or'').lower()in ('qwen studio.exe','rocketleague.exe','rustingstrata.exe','reader.exe','ordered.exe','llama-server.exe'):raise RuntimeError('Competing instance')
def submit(tag,items,tap=False,binding=None,parent=False):
    check();basics()
    config=read(D2/'wire-build.json')
    binary=D2/'ordered.exe'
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

import course,cases
def dataset():
    saved=read(ROOT/'course.json')
    assert course.sig(saved)==course.sig(course.settings(course.build(read(D2/'release/lessons.json'))))=='d635d38aebda0e7d961f1b6f9eed42dcda9d9a107f0d548f73725afbd107c7e4'
    return [course.native(r)for r in saved['rows']]
def parity():
    examples=dataset()
    rendered=[];owners=[]
    for i,r in enumerate(examples):
        for j,m in enumerate(r['messages']):
            if m['role']=='assistant':
                owners.append([i,j])
                rendered.append(dict(model='qwen4-local',messages=r['messages'][:j],tools=r['tools'],reasoning_effort='none',chat_template_kwargs={'enable_thinking':False}))
    fresh=[cases.body(next(c for c in cases.items if c['id']==x['id']),x['order'],x['effort'])for x in cases.schedule()]
    wire=b'\n'.join(json.dumps(x).encode()for x in rendered+fresh)+b'\n'
    outputs={}
    for name in ('reader','release'):
        binary=D2/('cpu-'+name+'.exe')
        require(binary,read(D2/'release/prefixes.json')['programs'][name]['binary'])
        proc=subprocess.run([str(binary),str(RIG/'models'/model_files[0])],input=wire,capture_output=True,check=True)
        outputs[name]=hashlib.sha256(proc.stdout).hexdigest()
    assert outputs['reader']==outputs['release']
    ids=[json.loads(x)['tokens']for x in proc.stdout.splitlines()]
    assert len(owners)==48 and len(ids)==48+68
    rec=dict(programs=outputs,reference=[dict(owner=x,prefix=t)for x,t in zip(owners,ids[:48],strict=True)],
             tests=[dict(wire=hashlib.sha256(json.dumps(x).encode()).hexdigest(),length=len(t),digest=digest(t)) for x,t in zip(fresh,ids[48:],strict=True)])
    f=ROOT/'parity.json'
    if f.exists():assert rec==read(f)
    else:write(f,rec)
    log('checked 48 training prefixes and 68 live inputs')
def verify_prefix(data):
    rec=read(ROOT/'parity.json')
    samples=read(ROOT/'course.json')['rows']
    found=0
    for i,(row,case)in enumerate(zip(data,samples,strict=True)):
        assert row['id']==case['id']
        assert (row['tokens'][row['spans'][0][0]]==course.TOKEN)==case['required']
        checks=[v for v in rec['reference'] if v['owner'][0]==i]
        for (a,b),v in zip(row['spans'],checks,strict=True):
            assert row['tokens'][:a]==v['prefix'];found+=1
    assert found==48
def initial():
    p=dataset()
    training=submit('train',p,tap=True)
    verify_prefix(training)
    probe=[dict(x,d2_score=True)for x in p]
    ref=submit('original',probe)
    verify_prefix(ref)
    noop=submit('zero',probe,binding=zero)
    assert ref==noop and sha(RUN/'original/index.jsonl')==sha(RUN/'zero/index.jsonl')
    log('original and zero scores equal')
def post():
    items=[dict(x,d2_score=True)for x in dataset()]
    ref=rows(RUN/'original/index.jsonl')
    ok=sha(RUN/'original/index.jsonl')==sha(RUN/'zero/index.jsonl')
    assert ok
    for tag in ['imitate','single','varied','back']:
        binding=None if tag=='back'else EXPORTS/tag
        if binding:require(binding/'side.q8',read(ROOT/'exports.json')[tag]['total']['sha'])
        answer=submit(tag,items,binding=binding)
        verify_prefix(answer)
        if tag=='back':assert answer==ref and sha(RUN/'back/index.jsonl')==sha(RUN/'original/index.jsonl')
        else:assert answer!=ref
    write(ROOT/'control.json',dict(ok=True,runs={k:read(RUN/k/'receipt.json')for k in ('train','original','zero','imitate','single','varied','back')}))
    log('prediction and restore checks passed')
if __name__=='__main__':{'before':initial,'after':post,'parity':parity}[sys.argv[1]]()
