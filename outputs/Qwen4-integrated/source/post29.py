"""After all local work is complete, check original weights, sealed file, profile, idle state."""
from agent29 import *
import identity15
def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def post():
    assert identity15.snapshot()==read(O/'Qwen4-evidence-policy/postflight.json')['ordinary']
    baseline=read(R4/'postflight.json')['original_files']
    for k,x in baseline.items():
        assert sha(APP/'models'/k)==x
        print('Original model shard verified',k,flush=True)
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    r.check();r.bind('r4')
    assert not any(t.info['exe']and Path(t.info['exe'])==r.BIN for t in r.st.psutil.process_iter(['exe']))
    intervals={}
    for folder in sorted(RUN.iterdir()):
        assert folder.name in ['main','long','follow','paired','short','factor']
        x=read(folder/'before.json');y=read(folder/'restored.json')
        assert x['state']['model']==y['state']['model']=='qwen4-local' and not y['state']['unloaded']
        intervals[folder.name]=[x['at'],y['at']]
    state=r.st.status()
    assert state['model']=='qwen4-local'and state['ctx']==135168
    assert {'main','long','follow','paired'}<=set(intervals)
    save(OUT/'postflight.json',dict(device='NVIDIA GeForce RTX 4060 8 GB',profile_unchanged=True,original_files=baseline,
          weights_unchanged=True,reserve_unchanged=True,ordinary_restored=True,intervals=intervals,at=now(),rental=0,hosted_teachers=0))
    print(state,intervals)
if __name__=='__main__':post()
