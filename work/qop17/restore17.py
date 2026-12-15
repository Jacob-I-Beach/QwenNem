"""Verify the unmodified installed checkpoint and that no profile was changed."""
from paths17 import *
sys.path.insert(0,str(H.parent/'qop15'))
import identity15 as identity,server17
def run():
    before=read(O/'Qwen4-tool-discovery/identity.json')
    active=identity.snapshot()
    assert active==before['settings']
    ref=read(PRIOR/'checkpoint.json')
    for name,d in ref['shards'].items():
        f=APP/'models'/name;assert sha(f)==d['sha256'] and f.stat().st_size==d['bytes']
        print('Verified',name,flush=True)
    sealed=O/'Qwen4-supervision/future-replication.zip'
    test=sha(sealed)==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    assert test
    life={k:{i:read(H/'runs'/k/(i+'.json')) for i in ['before','restored']}for k in ('verify','menu','activations','fine','stability','warm','propagation','labels','mixed')}
    assert all(g['restored']['state']['model']=='qwen4-local' and not g['restored']['state']['unloaded']for g in life.values())
    save(OUT/'verification-host.json',dict(at=now(),settings=active,checkpoint=ref,matched=True,unseen_archive_digest_matched=test,sessions=life,state=server17.status()))
    print('Verified service',server17.status(),now())
if __name__=='__main__':run()
