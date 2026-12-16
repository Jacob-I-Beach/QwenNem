"""Exploratory causal probe on the R3 parent in the high precision four-block reconstruction.
No actual tool is invoked. Reversed branches are paired with an unchanged repeat."""
from base28 import *
def plan():
    idx=base26.load(RUN/'mechanism/pairs/index.jsonl')
    chosen=[]
    for a,b in zip(idx[::2],idx[1::2]):
        av,bv=a['tokens'],b['tokens']
        assert len(av)==len(bv)
        assert [i-len(av)for i,(x,y)in enumerate(zip(av,bv))if x!=y]==[-15]
        if a['id'][2:4]==format(int(a['id'][:2])%4,'02b'):chosen.append(a['id'][:-1])
    assert len(chosen)==12
    freeze(OUT/'patch-plan.json',dict(source=sha(H/'swap28.py'),candidate=sha(OLD/'exports/complete.json'),cases=sha(OUT/'probe-plan.json'),
      selected=chosen,design='96 unaltered R3 parent readings in reconstructed BF16 suffix. One preselected pair per subject in both directions gets an unchanged repeat, irrelevant pre-cue control, cue position alone, post-cue through penultimate, final position alone, and all positions except the final. Compare requested minus rival digit logits. Full donor is the measured opposite question. No natural response or whole-project claims.'))
def run():
    plan()
    from depth28 import Depth,States,torch,DEVICE
    m=Depth();m.enabled=False
    data=States(RUN/'mechanism/pairs')
    raw=read(OUT/'native-probes.json')
    inp=read(OUT/'probe-plan.json')['metadata']
    keys=read(OUT/'patch-plan.json')['selected']
    info={};swaps=[]
    with torch.inference_mode():
        def calc(x,meta):
            scores=m.forward(x,torch.tensor([len(x)-1],device=DEVICE))[0]
            ids=[raw['ids'][str(n)][0]for n in meta['values']]
            a=meta['requested']
            return dict(gap=float(scores[ids[a]]-scores[ids[1-a]]),top=int(scores.argmax()),direct=int(scores.argmax())==ids[a])
        for i,v in enumerate(data.rows):
            k=v['id'];info[k]=calc(data.get(i),inp[k])
            if i%16==15:print('Baselines',i+1,now(),flush=True)
        for j,key in enumerate(keys):
            for i in (0,1):
                k=key+str(i);donor=key+str(1-i)
                d=next(q for q,v in enumerate(data.rows)if v['id']==k)
                a=data.get(d);b=data.get(d+(1 if not i else -1))
                row={'id':k,'native':info[k]['gap'],'donor':-info[donor]['gap'],'prefix_max':float((a[:-15]-b[:-15]).abs().max())}
                for label,seg in [('repeat',slice(0,0)),('prefix',slice(0,-15)),('cue',slice(-15,-14)),('middle',slice(-14,-1)),('last',slice(-1,None)),('all_before_last',slice(0,-1))]:
                    x=a.clone();x[seg]=b[seg];row[label]=calc(x,inp[k])['gap']
                swaps.append(row)
            print('Pair',j+1,now(),flush=True)
    save(OUT/'patches.json',dict(ordinary=info,patches=swaps))
def score():
    d=read(OUT/'patches.json');meta=read(OUT/'probe-plan.json')['metadata'];r=d['ordinary'];tr=d['patches']
    q={}
    for n in ['repeat','prefix','cue','middle','last','all_before_last','donor']:
        q[n]=dict(shift=statistics.mean(y['native']-y[n]for y in tr),median_shift=statistics.median(y['native']-y[n]for y in tr),switched=sum((y['native']>0)!=(y[n]>0)for y in tr),max_abs=max(abs(y['native']-y[n])for y in tr))
    totals={}
    for late in [False,True]:
        ks=[k for k in r if meta[k]['correct_last']==late]
        totals['requested_last'if late else'requested_first']=dict(n=len(ks),direct=sum(r[k]['direct']for k in ks),ranked=sum(r[k]['gap']>0 for k in ks),mean_margin=statistics.mean(r[k]['gap']for k in ks))
    res=dict(summary=q,orders=totals,scope='Paired single-digit preference in the reconstructed suffix, synthetic short prompts, 12 subjects, two directions per intervention. Overlapping causal paths do not sum to one.')
    save(OUT/'patch-stats.json',res);print(res)
if __name__=='__main__':
    if '--run'in sys.argv:run();score()
    elif '--score'in sys.argv:score()
    else:plan()
