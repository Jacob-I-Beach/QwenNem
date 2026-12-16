"""Confirm unchanged host and release integrity after all GPU jobs."""
from base28 import *
import runtime28 as r
sys.path.insert(0,str(P/'qop15'))
import identity15
def run():
    assert identity15.snapshot()==read(O/'Qwen4-evidence-policy/postflight.json')['ordinary']
    shas=read(OLD/'postflight.json')['shards']
    for k,v in shas.items():
        assert sha(APP/'models'/k)==v
        print('Verified',k,flush=True)
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    for ref in ['r3','same','r4','upper']:r.bind(ref)
    assert not any(p.info['exe']and Path(p.info['exe'])==r.BIN for p in r.st.psutil.process_iter(['exe']))
    assert not any(p.info['exe']and Path(p.info['exe'])==H/'r4draft.exe'for p in r.st.psutil.process_iter(['exe']))
    checks={}
    loaded=[]
    for linefile in sorted(RUN.glob('*/*/stderr.log')):
        if not (linefile.parent/'config.json').exists():continue
        conf=read(linefile.parent/'config.json')
        if 'variant'not in conf:continue
        route=conf['variant'];b=r.bind(route)
        probe=linefile.parent.parent.name in ('draft-paired','draft-verified')
        assert conf['engine']==read(OUT/('r4draft-build.json' if probe else 'r4-build.json'))['digest']
        log=linefile.read_text('utf8',errors='replace')
        got=[s for s in log.splitlines()if 'research tensor overlay:'in s]
        if b is not None:assert len(got)==1 and str(b.parent/'weights.q8')in got[0],linefile.parent.name
        else:assert not got
        loaded.append(dict(study=linefile.parent.parent.name,part=linefile.parent.name,role=route,live_path_checked=True,payload=sha(b.parent/'weights.q8')if b else None))
    for group in ['menu','draft','draft-main','draft-paired','draft-verified','handoff','edge-native','edge-replay','edge-input','edge-r3','edge-upper-rounded','edge-r4-rounded']:
        folder=RUN/group
        if not folder.exists():continue
        first,last=read(folder/'before.json'),read(folder/'restored.json')
        assert last['state']['model']=='qwen4-local'and not last['state']['unloaded']
        checks[group]=[first['at'],last['at']]

    for n in ['mechanism','calibration','activation','reader','training-states','control-retry','training','identity','transfer','stream','specificity','overlap','application','demo']:
        loc=RUN/n
        a,b=read(loc/'before.json'),read(loc/'restored.json')
        assert a['state']['model']==b['state']['model']=='qwen4-local'and not b['state']['unloaded']
        checks[n]=[a['at'],b['at']]
    state=r.st.status();assert state['model']=='qwen4-local'and state['ctx']==135168
    save(OUT/'postflight.json',dict(original_files=shas,profile_unchanged=True,server_restored=True,release_reserve_unchanged=True,
         handoffs=checks,loaded=loaded,at=now(),rental=0,research_processes=0,device='RTX 4060 8 GB'))
    print(state)
if __name__=='__main__':run()
