"""Resume only the outstanding, previously exposed scope checks. Never open the future reserve."""
from paths16 import *
import contextlib,threading,stock12 as st,psutil
S=H.parent/'qwen4-supervision'
T=O/'Qwen4-supervision'
sys.path.insert(0,str(S))
import rehearse as old,device,scope_results
def timing(start,end):
    q=[]
    for line in (APP/'state/usage.json').read_bytes().splitlines():
        if line.strip():
            record=json.loads(line)
            t=int(record['at']);duration=(record['prefill_ms']+record['decode_ms'])/1000
            if t<=end and t+duration+1>=start:q.append(t)
    return len(q)
def check():
    old.protocol()
    seed=read(S/'scope-rehearsal/final/ember-release-1.json')
    assert seed['system_sha256']==sha(APP/'state/qwen-desktop-profile/QWEN.md')
    assert sha(device.ENGINE)==read(S/'servers/scope-final/receipt.json')['renderer_sha256']
    assert not any(x['overlap']for x in read(OUT/'prior-overlap.json')['previous_finals'])
    assert not (WT/'gpu-owner.lock').exists()
    assert sha(T/'future-replication.zip')==old.frozen()['future_replication_sha256']
    return seed
def run():
    seed=check()
    st.available()
    assert st.status()['busy']==0
    start=old.serving
    @contextlib.contextmanager
    def reserved(arm,tag):
        st.idle()
        suffix=tag+'-r16'
        assert not (S/'servers'/suffix).exists()
        with start(arm,suffix)as _:
            pid=read(S/'servers'/suffix/'receipt.json')['pid']
            active=psutil.Process(pid)
            assert Path(active.exe()).resolve()==device.ENGINE.resolve()
            finished=threading.Event()
            samples=[]
            def monitor():
                while not finished.wait(1):
                    try:
                        st.idle()
                        if (H/'pause').exists():raise RuntimeError('pause requested')
                    except Exception:
                        samples.append(False)
                        if active.is_running():active.terminate()
                        break
                    samples.append(True)
            t=threading.Thread(target=monitor,daemon=True);t.start()
            try:yield
            finally:
                finished.set();t.join(6)
                save(OUT/('legacy-'+arm+'-monitor.json'),dict(samples=len(samples),all_clear=all(samples)))
            assert samples and all(samples)
    old.serving=reserved
    old.main()
    checks()
def checks():
    seed=check()
    scores,recs=scope_results.scope_results()
    assert len(recs)==len(scores)==6
    records=[]
    for r in recs:
        assert r['runtime']==seed['runtime']and r['system_sha256']==seed['system_sha256']
        assert r['weight_sha256']==old.frozen()['weight_sha256'][r['arm']]
        assert r['file_hashes']
        conflicts=timing(r['started_at'],r['started_at']+r['seconds'])
        records.append(dict(id=r['id'],arm=r['arm'],possible_overlap=conflicts,bytes_verified=True,
             sha=sha(S/'scope-rehearsal'/r['arm']/(r['id']+'.json'))))
        assert not conflicts,(r['arm'],r['id'])
    save(OUT/'legacy-closeout.json',dict(scores=scores,checks=records,unchanged_service=st.status(),
        caveat='Two previously seen projects, later day for the four remaining attempts, not a transfer set. Runtime and daily guide matched. Windows of recorded inference do not overlap ordinary usage. Preserve earlier invalid start and charging of timeouts. No claim of identical starting thermal or prompt-cache state.'))
    print([(v['arm'],v['id'],v['complete'],v['seconds']) for v in scores],now())
if __name__=='__main__':
    if '--live'in sys.argv:run()
    elif '--score'in sys.argv:checks()
    else:print('Frozen projects and runtime',check()['runtime'])
