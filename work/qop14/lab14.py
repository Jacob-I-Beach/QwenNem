"""RTX 4060 text lab. Reuse the authenticated, single-tenant lifecycle from items 89 and 90."""
from paths14 import *
import contextlib,gzip
import test13 as t,stock12 as stock,grade13 as g
D=H/'measure'
stock.ROOT_BENCH=D
D.mkdir(exist_ok=True)
for n in [4096,32768,131072]:
    src=OLD/'measured'/f'{n}.txt.gz';dst=D/src.name
    if not dst.exists():shutil.copyfile(src,dst)
    assert sha(dst)==sha(src)
DELTA=H/'delta.exe'
def check():
    assert sha(DELTA)==read(OUT/'delta-build.json')['digest']
    assert sha(t.STOCK)==read(P/'screen-plan.json')['release']
    assert sha(OUT/'delta.patch')==read(OUT/'delta-build.json')['patch']
    if (H/'pause').exists():raise RuntimeError('Paused')
    stock.available()
# name: fixed workspace or (wide, standby, threshold, incremental)
MODES=dict(static2=(2048,0,0,0),static4=(4096,0,0,0),low=(4096,512,1024,0),lowpart=(4096,512,1024,1),mid=(4096,2048,2049,0),midpart=(4096,2048,2049,1),release=(2048,0,0,0),previous=(2048,0,0,0))
@contextlib.contextmanager
def server(folder,mode,*,fixed=False,verify=False,force=False):
    check();chunk,idle,trigger,part=MODES[mode]
    exe={'release':t.STOCK,'previous':OLD/'flex.exe'}.get(mode,DELTA)
    env=['RS_PHASE_SMALL','RS_PHASE_MIN','RS14_PARTIAL','RS14_READBACK','RS14_FORCE_REFILL','RS_PHASE_TEST_PRESSURE','RS_PHASE_TEST_RETRY']
    assert not any(os.environ.get(x)for x in env)
    orig=t.settings
    try:
        t.settings=lambda k:(exe,chunk,idle)
        mgr=t.serve(folder,mode,fixed)
        if idle:os.environ['RS_PHASE_MIN']=str(trigger)
        for k,v in [('RS14_PARTIAL',part),('RS14_READBACK',verify),('RS14_FORCE_REFILL',force)]:
            if v:os.environ[k]='1'
        with mgr as z:
            assert z['config']['engine']==sha(exe)
            save(folder/'profile.json',dict(mode=mode,chunk=chunk,standby=idle,threshold=trigger,partial=part,fixed=fixed,readback=verify,force=force))
            yield z
    finally:
        t.settings=orig
        for k in env:os.environ.pop(k,None)
    phases=t.phases(folder)
    save(folder/'phases.json',phases)
    pools=[]
    for line in (folder/'stderr.log').read_text(encoding='utf8',errors='replace').splitlines():
        if 'POOLS14 resize ' in line:
            item={k:int(v)for k,v in re.findall(r'(\w+)=(\d+)',line.split('POOLS14 resize ')[1])}
            assert item['partial']==part
            if not item['fallback']:assert item['local']+item['host']+item['held']==item['after']
            if verify:assert item['checked']==item['after']
            pools.append(item)
    save(folder/'pools.json',pools)
    if idle:
        assert phases[0]['threshold']==trigger
        print('Switch events',folder.name,[(e['event'],e.get('new'),e.get('slots'),e.get('total_ms'))for e in phases if e['event']!='keep'],flush=True)
def collect(group):
    root=D/group
    ds={k:read(root/(k+'.json'))for k in ['before','restored']}
    ds['conditions']={}
    for f in sorted(root.iterdir()):
        if not(f.is_dir()and(f/'profile.json').exists()):continue
        files={p.name:p for p in f.glob('*.json')}
        cfg=read(f/'config.json')
        rows=[read(p)for name,p in files.items()if name not in ('profile.json','config.json','phases.json','pools.json','usage.json','mcp.json') and not name.endswith('-samples.json')]
        rows.sort(key=lambda r:r['index'])
        for x in rows:x['telemetry_hash']=digest(enc(read(f/(x['tag']+'-samples.json'))))
        lg=[{k:y[k]for k in ['prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish']}for line in (f/'usage.json').read_bytes().splitlines()if line.strip()for y in [json.loads(line)]]
        ds['conditions'][f.name]=dict(config=cfg,profile=read(f/'profile.json'),rows=rows,events=read(f/'phases.json'),pools=read(f/'pools.json'),ledger=lg)
    save(OUT/(group+'.json'),ds)
    return ds
def pilot():
    docs=t.b.documents()
    with stock.reserve('pilot') as root:
        for m in ('release','previous','static2'):
            with server(root/m,m,fixed=True)as z:
                assert z['config']['slots']==512
                t.primer(z);t.longpair(z,docs,4096)
        for m in ['midpart','lowpart','forced']:
            with server(root/m,m if m!='forced'else'midpart',verify=True,force=m=='forced')as z:
                t.primer(z);x,y,msg=t.longpair(z,docs,4096)
                if m!='forced':t.append_sequence(z,msg,docs)
    ds=collect('pilot');q=g.assess(ds)
    for tag in ['primer','cold4096-1','warm4096-1']:
        z=[v for v in q if v['mode']in ('release','previous','static2')and v['tag']==tag]
        assert len(z)==3 and len({v['reply_digest']for v in z})==len({v['request_digest']for v in z})==1
    assert all(r['pass_check']is not False for r in q)
    for name in ('midpart','lowpart','forced'):
        p=ds['conditions'][name]['pools']
        assert len(p)>0 and all(r['checked']==r['after'] for r in p)
        if name=='forced':assert any(r['fallback'] for r in p)
        else:assert any(r['local'] for r in p)and not any(r['fallback'] for r in p)
    print('Pilot passed',len(q),'requests, bytes compared',sum(e['checked']for a in ds['conditions'].values()for e in a['pools']),now())
if __name__=='__main__':pilot()
