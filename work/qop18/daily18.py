"""Use the existing host verification approach. No chat text or user media."""
from paths18 import *
import lab18 as lab,server18
sys.path.insert(0,str(H.parent/'qop15'))
import identity15 as identity
def run():
    ordinary=server18.status();assert not ordinary['busy']and not ordinary['unloaded']and not ordinary['loading']
    settings=identity.snapshot()
    assert settings==read(PRIOR/'verification-host.json')['settings']
    for name,v in lab.LINE['shards'].items():
        f=APP/'models'/name
        assert f.stat().st_size==v['bytes']and sha(f)==v['sha256']
        print('Hash verified',name,flush=True)
    digest=read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    assert sha(O/'Qwen4-supervision/future-replication.zip')==digest
    starts={k:{s:read(H/'runs'/k/(s+'.json'))for s in ['before','restored']} for k in ['device','smoke','scale','work','agent']}
    starts['park']={s:read(H/'runs/park'/(s+'.json'))for s in ['before','restored']}
    for a in ['agent','triage']:
        starts['follow/'+a]={s:read(H/'runs/follow'/a/(s+'.json'))for s in ['before','restored']}
    assert all(not q['restored']['state']['unloaded']and not q['restored']['state']['busy']for q in starts.values())
    assert identity.snapshot()==settings
    save(OUT/'verification-host.json',dict(at=now(),settings=settings,checkpoint=lab.LINE,seal_matches=True,starts=starts,service=server18.status()))
    print('Ordinary model verified',server18.status())
if __name__=='__main__':run()
