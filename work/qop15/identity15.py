"""Read only the selected local inference process and installation artifacts."""
from paths15 import *
import psutil,stock12
def snapshot():
    matches=[p for p in psutil.process_iter(['name','exe']) if p.info['name']=='rustingstrata.exe'and Path(p.info['exe'])==APP/'runtime/rustingstrata.exe']
    p,=matches;args=p.cmdline()
    assert (Path(p.cwd())/args[args.index('--model')+1]).resolve()==stock12.MODEL.resolve()
    flags={k:args[i+1] for i,k in enumerate(args)if k in ('--ctx','--chunk','--kv','--threads','--cache-ram','--alias','--mtp')}
    assert not any(k.startswith(('--lora','--overlay','--override','--adapter','--tensor','--draft'))for k in args)
    cfg=read(LIVE/'settings.json')
    return dict(runtime=sha(Path(p.exe())),flags=flags,adapter_flag=False,settings=sha(LIVE/'settings.json'),guide=sha(LIVE/'QWEN.md'),
            servers=list(cfg['mcpServers']),hooks=list(cfg['hooks']),desktop=cfg['model']['name'],active=stock12.MODEL.name)
def run():
    lineage=read(O/'Qwen4-weight-transfer/lineage.json')
    meta=snapshot()
    assert meta['runtime']==read(O/'Qwen4-phase-memory/screen-plan.json')['release']
    seen={}
    for name,ref in lineage['shards'].items():
        p=APP/'models'/name
        assert p.stat().st_size==ref['bytes']
        seen[name]=dict(bytes=p.stat().st_size,sha256=sha(p))
        print(name,seen[name]==ref,flush=True)
    assert seen==lineage['shards']and snapshot()==meta
    save(OUT/'identity.json',dict(at=now(),from_project=lineage['revision'],base=lineage['base_repo'],shards=seen,settings=meta,session=stock12.status()))
if __name__=='__main__':run()
