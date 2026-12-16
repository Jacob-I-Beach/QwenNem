"""Check daily state and the original file hashes, with bounded streaming reads."""
from common30 import *
import identity15
def verify():
    original=read(O/'Qwen4-evidence-policy/postflight.json')['ordinary']
    assert identity15.snapshot()==original
    checks=read(OUT/'protocol.json')['reference']
    for weight,h in checks.items():
        assert sha(APP/'models'/weight)==h
        print(weight,'confirmed',flush=True)
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    state=st.status();assert state['model']=='qwen4-local'and state['ctx']==135168
    intervals={}
    for name in ['precheck','direct','desktop','extended','trial']:
        p=RUN/name
        if name=='extended'and not read(OUT/'extended-ids.json'):continue
        begin,end=read(p/'before.json'),read(p/'restored.json')
        assert begin['state']['model']==end['state']['model']=='qwen4-local'and not end['state']['unloaded']
        intervals[name]=[begin['at'],end['at']]
    source=read(H/'preview-info.json');target=Path(source['path']);source.pop('path')
    from preview30 import PROVIDER
    assert sha(APP/'Start Local Qwen Desktop.ps1')==source['launcher']
    assert sha(d.n.RUNTIME/PROVIDER)==source['stock'] and sha(target/PROVIDER)==source['new']
    assert not (target/PROVIDER).samefile(d.n.RUNTIME/PROVIDER)
    assert sha(ENGINE)==read(OUT/'protocol.json')['exe']
    assert len([p for p in st.psutil.process_iter(['exe'])if p.info['exe']and Path(p.info['exe'])==ENGINE])==1
    save(OUT/'postflight.json',dict(engine=sha(ENGINE),original_shards=checks,profile_intact=True,ordinary_restored=True,
        reserve_intact=True,separate_runtime=source,device='RTX 4060 8 GB',intervals=intervals,at=now(),rental_usd=0,external_models=0))
    print('Daily model restored',state,now())
if __name__=='__main__':verify()
