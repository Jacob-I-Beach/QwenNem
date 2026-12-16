"""Separate the previous trained delta and the change of execution path at identical input bytes."""
from base28 import *
import runtime28 as r
from probe28 import probes
def compare():
    rows,_=probes()
    with r.st.reserve('reader')as root:
        rep=r.capture(root,'prior',rows,False,r.bind('r3'))
    after=base26.load(root/'prior/index.jsonl')
    before=base26.load(RUN/'mechanism/pairs/index.jsonl')
    assert all(v['tokens']==w['tokens']and v['id']==w['id']for v,w in zip(before,after,strict=True))
    save(OUT/'r3-native.json',dict(receipt=rep,rows=after,base=before))
def gpu():
    from depth28 import Depth,States,torch,DEVICE
    m=Depth();m.enabled=False;m.parent={}
    d=States(RUN/'mechanism/pairs');meta=read(OUT/'probe-plan.json')['metadata'];ids=read(OUT/'native-probes.json')['ids']
    out={}
    with torch.inference_mode():
        for i,t in enumerate(d.rows):
            k=t['id'];a=meta[k];v=a['values'];y=m.forward(d.get(i),torch.tensor([len(t['tokens'])-1],device=DEVICE))[0]
            j=a['requested']
            out[k]=dict(gap=float(y[ids[str(v[j])][0]]-y[ids[str(v[1-j])][0]]),top=int(y.argmax()))
    save(OUT/'base-bf16.json',out)
def report():
    reader=read(OUT/'r3-native.json');base=read(OUT/'base-bf16.json');patch=read(OUT/'patches.json')['ordinary']
    stats={};extra={};meta=read(OUT/'probe-plan.json')['metadata'];ids=read(OUT/'native-probes.json')['ids']
    for name,data in [('native_original',reader['base']),('native_r3',reader['rows']),('bf16_original',base),('bf16_r3',patch)]:
        top={x['id']:x['top'][0]for x in data}if 'native'in name else {k:v['top']for k,v in data.items()}
        stats[name]=sum(v==ids[str(meta[k]['value'])][0]for k,v in top.items())
        extra[name]=dict(collections.Counter(v for k,v in top.items()if v!=ids[str(meta[k]['value'])][0]))
    save(OUT/'path-control.json',dict(n=96,hits=stats,other_tokens=extra,note='The same 96 digit prompts from twelve subjects. Compare first answer tokens only. Native R3 and original use identical token inputs. Higher precision changes execution and the upper network, not the lower blocks.'))
    print(stats,extra)
if __name__=='__main__':
    if '--gpu'in sys.argv:gpu()
    else:
        from device28 import invoke
        compare()
        invoke('bf16-control','factorial28.py',['--gpu'])
        report()
