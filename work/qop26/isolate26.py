"""Exploratory factorial withdrawal at the actual deployed Q8 precision. No retraining."""
from base26 import *
import transfer26 as test
GROUPS={'A':'attn_output','R':'ssm_out','F':'ffn_down_shexp'}
def construct():
    a=read(OUT/'selection.json');assert a['chosen']=='r2'
    x=test.engine.binding('r2');y=test.engine.binding('noop')
    shape=read(x);assert shape==read(y)
    one=(x.parent/'weights.q8').read_bytes();zero=(y.parent/'weights.q8').read_bytes()
    for tag in ['A','R','F','AR','AF','RF']:
        p=H/'variants'/tag;p.mkdir(exist_ok=True)
        data=bytearray(zero)
        sources={}
        for key,r in shape['tensors'].items():
            use=any(GROUPS[c]in key for c in tag)
            at,sz=r['offset'],r['span']
            if use:data[at:at+sz]=one[at:at+sz]
            sources[key]='r2'if use else 'noop'
        file=p/'weights.q8'
        if file.exists():assert file.read_bytes()==data
        else:file.write_bytes(data)
        save(p/'binding.json',shape)
        save(OUT/'exports'/(tag+'.json'),dict(digest=sha(file),binding=sha(p/'binding.json'),sources=sources))
def plan():
    construct()
    return freeze(OUT/'withdrawal-plan.json',dict(parent=sha(OUT/'test-plan.json'),driver=sha(H/'isolate26.py'),group=GROUPS,
        order=['noop','AR','F','A','RF','R','AF','r2'],cases=['private3','online1','online3','bread0','roster0','clock','revision','slicing'],
        design='Post hoc eight-way Q8 component ablation. Eight already exposed cases selected for changed actions, delivery or content. Each subset contains byte-identical original blocks wherever the update is withdrawn. Includes baseline and full edit in the same sequence. Each configuration has a separate fixed-placement process and readiness turn. Compare the initial source choice, private boundary, completed handoff, losses and interactions. This set cannot justify promoting any subset. Test separately before use.'))
def run():
    print(plan(),flush=True)
    p=read(OUT/'withdrawal-plan.json')
    pool={j['id']:j for j in read(OUT/'transfer-inputs.json')['items']}
    with test.engine.st.reserve('withdrawal')as root:
        for tag in p['order']:
            if not (OUT/'withdrawal'/(tag+'.json')).exists():
                test.one(root,tag,[pool[k] for k in p['cases']],'withdrawal')
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
