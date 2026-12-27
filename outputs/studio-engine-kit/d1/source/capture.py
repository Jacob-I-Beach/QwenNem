import sys,subprocess,os,shutil,json,hashlib,time,psutil
from pathlib import Path
from inventory import ROOT,W,O,original,file_hash
import focus,protocol,judge,tasks
def write(p,x):p.write_bytes((json.dumps(x,indent=2)+'\n').encode())
def read(p):return json.loads(p.read_bytes())
def rows(p):return [json.loads(x)for x in (p/'index.jsonl').read_bytes().splitlines()]
def check():
    if (ROOT/'halt').exists():raise InterruptedError
    for x in psutil.process_iter(['name']):
        if (x.info['name']or'').lower()in ('qwen studio.exe','rocketleague.exe','rustingstrata.exe','llama-server.exe'):raise RuntimeError('competing process')
def capture(root,tag,items,mode='off',parent=False):
    check()
    d=root/tag
    model=next((original/'models').glob('*00001-of-00002.gguf'))
    binary=W/'qop28/r4.exe' if parent else ROOT/'reader.exe'
    build=read(ROOT/'build.json')
    assert file_hash(binary)==build['parent' if parent else 'binary']
    assert build['parent']==read(ROOT/'identity.json')['tools']['r4']
    if (d/'receipt.json').is_file():
        receipt=read(d/'receipt.json')
        assert receipt['input']==protocol.digest(items)and receipt['binary']==file_hash(binary)
        assert file_hash(d/'index.jsonl')==receipt['index']
        return rows(d)
    d.mkdir(parents=True)
    job=d/'tasks.json'
    write(job,dict(rows=items,dir=str(d)))
    path=d/'cache/rusting_strata';path.mkdir(parents=True)
    for f in (W/'qop2/cache/rusting_strata').glob('*.cubin'):shutil.copyfile(f,path/f.name)
    env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','PATHEXT','SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','TEMP','TMP','PROGRAMFILES','PROGRAMFILES(X86)','NUMBER_OF_PROCESSORS','PROCESSOR_ARCHITECTURE','PROGRAMDATA','USERNAME'}}
    env.update(STRATA_NVRTC=str(original/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(path.parent),
        STRATA_NO_UPDATE_CHECK='1',STRATA_EXPERT_MB='1600',RS27_JOB=str(job),USERPROFILE=str(d),LOCALAPPDATA=str(d),HOME=str(d))
    if mode in ('noop','roundtrip'):
        env['RS16_OVERLAY']=str(ROOT/'exports'/mode/'binding.json')
    if mode=='tap':env['RS27_DEST']=str(d)
    if mode=='swap':env['D1_SOURCE']=str(root/'tapped')
    env['PATH']=str(original/'runtime')+os.pathsep+env['PATH']
    args=[str(binary),'chat','--backend','cuda','--gpu','--model',str(model),'--ctx','135168','--kv','q8','--threads','8','--chunk','2048','--mtp','0','--fixed-experts','--think','false','--vram-margin','512','-n','8']
    t=time.monotonic()
    print(time.strftime('%X'),tag,len(items),flush=True)
    with (d/'engine.log').open('wb')as log:
        proc=subprocess.Popen(args,cwd=d,env=env,stdout=log,stderr=log,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while proc.poll()is None:
                try:proc.wait(3)
                except subprocess.TimeoutExpired:
                    check()
                    if time.monotonic()-t>1600:raise TimeoutError(tag)
        finally:
            if proc.poll()is None:proc.terminate();proc.wait(12)
    if proc.returncode:raise RuntimeError((d/'engine.log').read_text('utf8',errors='replace')[-650:])
    if mode in ('noop','roundtrip'):
        assert 'research tensor overlay: 30 validated bindings' in (d/'engine.log').read_text('utf8',errors='ignore')
    data=rows(d)
    assert [a['id']for a in data]==[a['id']for a in items]
    n=sum(len(r['tokens'])for r in data)
    if mode=='tap':
        for i in range(40):
            assert (d/f'x{i}.f32').stat().st_size==(n if i in focus.locked()['blocks']else len(items))*8192*4
    receipt=dict(seconds=round(time.monotonic()-t,3),binary=file_hash(binary),input=protocol.digest(items),n=len(items),tokens=n,index=file_hash(d/'index.jsonl'))
    write(d/'receipt.json',receipt)
    print(time.strftime('%X'),tag,receipt['seconds'],'s',n,'tokens',flush=True)
    return data
def examples():
    # These serve only to check supervised alignment and gradients, never as model inputs on the main tests.
    return [dict(id='fixture-'+s,messages=[dict(role='user',content=next(c['prompt']for c in tasks.cases if c['id']==s)),dict(role='assistant',content=answer)])for s,answer in [
        ('routes0',judge.reference('routes',0)),('attendance1',judge.reference('attendance',1)),('signal0','5/32. In 40 equally weighted scans, 24 east-only, 2 west-only, 6 both and 8 neither give 32 reports. The west gets two solo and half the six ties.'),
        ('bench1','Yes. A precedes B which precedes D, and C also precedes D. The three orders are ABCD, ACBD and CABD.')]]
def design():
    return dict(**focus.locked(),extras=examples(),controls='No model update. Identical fixed settings against original researcher binary with no overlay. Supervision checked separately on four authored transcripts. No eligibility for future blinded tests.')
def run(root):
    queries=focus.rows()+examples()
    ctrl=capture(root,'untapped',queries,parent=True)
    obs=capture(root,'tapped',queries,'tap')
    assert all({k:x[k]for k in a}==a for a,x in zip(ctrl,obs)),'untapped mismatch'
    no=capture(root,'noop',queries,'noop')
    assert no==obs, 'zero-delta control did not reproduce original'
    new=capture(root,'roundtrip',queries,'roundtrip')
    print('reencoded',sum(r['top'][0]!=v['top'][0]for r,v in zip(new,obs)),flush=True)
    off={};total=0
    for r in obs:
        off[r['id']]=total;total+=len(r['tokens'])
    paired=[];excluded=[]
    for j,(c,r)in enumerate(zip(focus.design(),obs)):
        if c['subject']%2 or c['order']!=(c['subject']//2)%2:continue
        v=obs[j^1]
        diffs=[z for z,(a,b)in enumerate(zip(r['tokens'],v['tokens']))if a!=b]
        n=len(r['tokens'])
        if len(diffs)!=1 or len(v['tokens'])!=n:
            excluded.append(c['id']);continue
        idx=diffs[0]
        for layer in focus.locked()['test_at']:
            for name,a,b in [('same',0,n),('opposite',0,n),('cue',idx,idx+1),('between',idx+1,n-1),('last',n-1,n)]:
                other=off[r['id'] if name=='same'else v['id']]
                paired.append(dict(queries[j],id=r['id']+'-'+str(layer)+'-'+name,swap=[layer,other,a,b]))
    assert len(paired)>=360,(len(paired),excluded)
    write(root/'swap-spec.json',dict(excluded=excluded,jobs=[dict(id=q['id'],swap=q['swap'])for q in paired]))
    print('Recorded exclusion list',excluded,'patches',len(paired),flush=True)
    capture(root,'swaps',paired,'swap')
if __name__=='__main__':
    lock=ROOT/'probe-plan.json'
    if not lock.exists():write(lock,design())
    assert protocol.digest(read(lock))==protocol.digest(design())
    print('mech',protocol.digest(design()))
    if sys.argv[1]!='check':run(ROOT/sys.argv[1])
