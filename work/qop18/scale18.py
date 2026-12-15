"""One extra CUDA kernel on the resident path. Native 32-scale repack is an explicit sham control."""
from paths18 import *
import lab18 as lab,probe18,types,subprocess
ORIGINAL=lab.BIN;CHECK=lab.check;CACHE=lab.kernels
ALT=H/'scale.exe'
def install():
    lab.BIN=ALT
    def ck():
        lab.BIN=ORIGINAL
        try:CHECK()
        finally:lab.BIN=ALT
        assert sha(ALT)==read(OUT/'scale-build.json')['digest']
    lab.check=ck
    def cache(p,n):
        CACHE(p,n)
        src=H/'runs/scale/cal1/cache/rusting_strata'
        dest=p/'rusting_strata'
        if src!=dest and src.exists():
            for f in src.glob('*.cubin'):
                if not (dest/f.name).exists():os.link(f,dest/f.name)
        return p
    lab.kernels=cache
def items(tag):
    group=tag[:3]
    # Six pairs spaced across the calibration and replication collections.
    return [q for j,q in enumerate(probe18.sets()[group][1])if j%4<2]
SCHEDULE=['cal1','cal4','rep4','cal2','cal3']
def plan():
    return freeze(OUT/'scale-plan.json',dict(original=sha(ORIGINAL),kernel=sha(ALT),driver=sha(H/'scale18.py'),instrument=sha(H/'numeric18.py'),
      design='On half of the prior pairs vary the Q8 activation scale group of routed GPU GEMVs only. One group per 32 or 256 elements. 1 re-packs both at 32. 2 changes input only, 3 changes down input only and 4 changes both. Compare every intervention in mode 1 to the original run. Hold Q8 KV, weights, prompt history, original attention, width and all inactive controls fixed. Recompile the CUDA module separately. No serving speed conclusions.',
      prediction='Changing both groupings will reduce mean absolute margin movement by at least half in both sets versus original grouping. Isolated changes may help less. Compare changed downstream IDs, vocab RMS and two-option flips. The first diagnostic applies to one token and a given prefix. Also check baseline top shifts and correctness between modes, even if placement becomes more stable. This is a follow-up on exposed data after seeing the original sensitivity.',
      schedule=SCHEDULE,cases={k:[x['id']for x in items(k)]for k in SCHEDULE}))
def execute():
    install();print('Grouping study',plan(),flush=True)
    with lab.st.reserve('scale')as root:
        for tag in SCHEDULE:
            if (OUT/(tag+'.json')).exists():continue
            def popen(*a,**kw):
                kw['env']['Q18_ROUND']=tag[-1]
                return subprocess.Popen(*a,**kw)
            lab.subprocess=types.SimpleNamespace(Popen=popen,DEVNULL=subprocess.DEVNULL,CREATE_NO_WINDOW=subprocess.CREATE_NO_WINDOW,TimeoutExpired=subprocess.TimeoutExpired,STDOUT=subprocess.STDOUT)
            folder=root/tag
            if folder.exists():raise RuntimeError('Investigate previous attempt')
            r=lab.probe(folder,items(tag),probe18.sets()[tag[:3]][0])
            ref=read(OUT/(tag[:3]+'.json'))
            assert ref['meta']==r['meta']
            print(tag,summary(tag),flush=True)
def summary(t):
    q=read(OUT/(t[:3]+'.json'));d={x['id']:x for x in q['data']}
    original=[d[x['id']]for x in items(t)]
    rows=read(OUT/(t+'.json'))['data']if len(t)==4 else original
    assert [x['id']for x in original]==[x['id']for x in rows]and len(rows)==12
    assert all(a['base']==a['end'] and a['labels']==b['labels'] for a,b in zip(rows,original))
    y=[(a['base'],r) for a in rows for r in a['rows']if r['rank']!=8]
    assert len(y)==960
    assert all(r['result']==x['base'] for x in rows for r in x['rows'] if r['rank']==8)
    return dict(original_equal=sum(a==b for a,b in zip(rows,original)),base_exact=sum(a['base']['hash']==b['base']['hash']for a,b in zip(rows,original)),
        winner_changed=sum(a['base']['top']!=b['base']['top']for a,b in zip(rows,original)),base_right=sum(a['base']['margin']>0 for a in rows),
        active=len(y),absolute=statistics.fmean(abs(a['margin']-r['result']['margin'])for a,r in y),rms=statistics.fmean(r['result']['drift']for _,r in y),
        reroutes=sum(bool(r['changes']) for _,r in y),max_delta=max(abs(a['margin']-r['result']['margin'])for a,r in y),
        flips=sum(a['top']!=r['result']['top']for a,r in y),pair_flips=sum((a['margin']>0)!=(r['result']['margin']>0)for a,r in y))
def analyze():
    ds={t:summary(t)for t in ['cal','rep']+SCHEDULE}
    save(OUT/'scale-results.json',ds);return ds
if __name__=='__main__':
    if '--live'in sys.argv:execute()
    print(analyze())
