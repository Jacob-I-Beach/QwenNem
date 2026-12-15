"""Isolated layer-24 tests. The previous learned models are never mounted here."""
from paths16 import *
import layer16 as layer,lab16 as lab,compile16 as build,counter16
def compile_extra():
    # Same upstream archive, separate source tree. Permit only two block-24 projections in this executable.
    build.SRC=H/'layer24-engine';build.extract()
    for rel in ['main.rs','gpu_model.rs','read16.rs','gguf.rs']:
        path='src/'+rel
        s=(SRC/path).read_text('utf8')
        if rel=='gguf.rs':
            original,=[v for v in s.splitlines()if 'unrecognized trial tensor'in v]
            s=s.replace(original,'            anyhow::ensure!((name=="blk.24.ffn_down_shexp.weight" || name=="blk.24.ffn_up_shexp.weight") && binding.ty==8,"not a block-24 probe");')
        (build.SRC/path).write_bytes(s.encode())
    build.build('signal')
    meta=read(OUT/'signal-build.json')
    meta['changes']='Same capture path as the earlier research build. One allowlist change, restricted to block 24 shared up/down. No change to installed engine.'
    save(OUT/'signal-build.json',meta)
def details():
    base=lab.load(H/'runs/binding/noop')
    q={};receipts={}
    for tag in layer.stages():
        path=H/'runs/ablation'/tag
        q[tag]=lab.load(path);receipts[tag]=read(path/'receipt.json')
        assert [z['id']for z in q[tag]]==[v['id']for v in base]
    assert base==q['untouched']
    return dict(scores=layer.evaluate(q),logits=q,receipts=receipts)
def live():
    assert layer.lock()==sha(OUT/'ablation-plan.json')
    lab.EXE=H/'signal.exe'
    def checked():
        assert __debug__ and sha(lab.EXE)==read(OUT/'signal-build.json')['digest']
        assert sha(lab.STOCK)==read(O/'Qwen4-tool-discovery/identity.json')['settings']['runtime']
        lab.st.available()
        if (H/'pause').exists():raise RuntimeError('Pause')
    lab.check=checked;lab.check()
    items=counter16.make()
    with lab.st.reserve('ablation')as root:
        for tag in layer.stages():
            p=root/tag
            bind=None if tag=='untouched'else OUT/'ablation'/tag/'binding.json'
            if not (p/'receipt.json').is_file():
                if bind:assert sha(bind.parent/'weights.q8')==read(OUT/'ablation-plan.json')['conditions'][tag]['digest']
                lab.invoke(root,tag,items,binding=bind)
            if tag=='untouched':assert lab.load(p)==lab.load(H/'runs/binding/noop')
    info=details();save(OUT/'ablation-results.json',info)
    for target,v in info['scores'].items():
        for split,q in v.items():
            print(target,split,'effect',round(q['mean'],4),'positive',q['positive'],'subgroups',q['group1'],q['group2'],flush=True)
if __name__=='__main__':
    if '--build'in sys.argv:compile_extra()
    if '--live'in sys.argv:live()
