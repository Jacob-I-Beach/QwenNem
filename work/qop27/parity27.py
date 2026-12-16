"""Untrained export test with real unprompted continuation on exposed training subjects."""
from eval27 import *
def compare():
    make_plan()
    card=records();cases=[(dict(card[k],questions=[card[k]['question']]*2),'lookup')for k in ['t000','t011','t201','t260']]
    probes=[];d={}
    with r.st.reserve('identity')as root:
        for tag in ['base','original']:
            b=evaluate(root,tag,tag,cases)
            assert b['config']['engine']==sha(r.BIN)
            rows=b['rows']
            # Match action arguments, tool observations, every answer, request hashes, cache counts and first logit digests.
            b0=dict(mask=digest(b['mask'].encode()),scores=[x['logits']['digest']for x in b['records']],
                results=[digest(enc({k:v for k,v in x.items()if k!='seconds'}))for x in rows],
                cache=[v['cached_tokens']for v in b['usage']],outputs=[x['completion_tokens']for x in b['usage']])
            d[tag]=dict(**b0,weight_binding=b['config']['binding'])
            probes.append(b0)
    save(OUT/'parity.json',dict(equal=probes[0]==probes[1],controls=d))
    assert probes[0]==probes[1]
    print('Original and no-op exact across',len(probes[0]['outputs']),'requests including primer',flush=True)
if __name__=='__main__':compare()
