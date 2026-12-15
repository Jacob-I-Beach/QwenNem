"""Verify provenance, original binaries and daily service restoration. Never extract the reserve."""
from paths20 import *
import service19 as svc
sys.path.insert(0,str(H.parent/'qop15'))
import identity15
def host():
    a=read(RESULTS/'integrity.json')
    snapshot=identity15.snapshot()
    assert snapshot==a['configuration']==read(PRIOR/'host.json')['runtime']
    for n,v in a['checkpoint']['shards'].items():
        f=APP/'models'/n
        assert f.stat().st_size==v['bytes']and sha(f)==v['sha256']
        print('Checked',n,flush=True)
    sealed=O/'Qwen4-supervision/future-replication.zip'
    assert sha(sealed)==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    receipts={stage:{t:read(W/stage/(t+'.json'))for t in ('before','restored')}for stage in ('start','applications')}
    assert all(not v['restored']['state']['unloaded']and not v['restored']['state']['busy']for v in receipts.values())
    alive=[p.pid for p in svc.st.psutil.process_iter(['name','exe'])if p.info['exe'] and Path(p.info['exe'])==svc.lab.BIN]
    assert not alive
    proof=dict(at=now(),unchanged=True,ordinary=snapshot,research_runtime=sha(svc.lab.BIN),lineage=a['checkpoint'],
       closed_archive_matches=True,original_profile_restored=receipts,live_study_processes=len(alive),ordinary_service=svc.st.status())
    save(RESULTS/'postflight.json',proof)
    print('Host verified',proof['ordinary_service'])
if __name__=='__main__':host()
