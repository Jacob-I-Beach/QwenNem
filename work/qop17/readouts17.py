"""Secondary analyses. A one-case readout is held to its original training center.
A second interchange scale uses the donor's actual prediction, including incorrect choices."""
from paths17 import *
import axes17,activation17 as main,pilot17 as p
import numpy as np
from math16 import Data
def axes():
    bank=read(PRIOR/'learning.json')
    d=Data(LAST/'runs/learning/base')
    param=np.load(OUT/'directions.npz')
    centers={}
    for kind in ('quantity','decision'):
        rows=[j for j,t in enumerate(bank[:80])if t['kind']==kind]
        for feat,t in [('h',slice(2565,4613)),('b',slice(512))]:
            x=d.block[24][rows,t].astype('d')
            v=param[kind+'_'+feat]
            centers[kind+'_'+feat]=float(np.mean((x@v)/np.linalg.norm(x,axis=1)))
    return centers
def measure(centers):
    param=np.load(OUT/'directions.npz')
    check={}
    for group in main.GROUPS:
        raw=read(OUT/(group+'-activation.json'))
        taps=main.pl.full(H/'runs/activations'/group)
        out=[]
        for i,t in enumerate(raw['items']):
            f=p.frame(taps,i,24)
            feat='h'if t['kind']=='decision'else'b'
            x=main.readpart(f,2048,2048)if feat=='h'else main.shared(f)
            k=t['kind']+'_'+feat;w=param[k]
            z=float(x@w/np.linalg.norm(x))-centers[k]
            out.append(dict(id=t['id'],pair=t['pair'],family=t['family'],kind=t['kind'],side=t['side'],coordinate=z,correct=bool((z>0)==(t['side']==1))))
        check[group]=out
    return check
def grade(records):
    result={}
    for group,items in records.items():
        result[group]={}
        raw=read(OUT/(group+'-activation.json'));r={x['id']:p.scores(x)for x in raw['interventions']}
        for kind in ('quantity','decision'):
            q=[s for s in items if s['kind']==kind];ids=[v['id']for v in q]
            paired=list(zip(q[::2],q[1::2]))
            assert all(x['pair']==y['pair'] and x['side']==0 and y['side']==1 for x,y in paired)
            true=[k for k in range(0,len(ids),2)if min(r[u]['base']['margin']for u in ids[k:k+2])>0]
            clean=[r[i]['base']['margin']for i in ids]
            full=[clean[i]+clean[i^1]for i in range(len(ids))]
            table={}
            for tag in r[ids[0]]:
                change=[c-r[j][tag]['margin']for c,j in zip(clean,ids)]
                den=sum(y*y for y in full)
                projected=sum(a*b for a,b in zip(change,full))/den if den>1e-8 else None
                good=[change[x]for k in true for x in [k,k+1]]
                table[tag]=dict(along_donor=projected,initially_both_right=len(true),mean_on_right=statistics.mean(good)if good else None,
                    reversals_on_right=sum(r[ids[x]][tag]['margin']<0 for k in true for x in (k,k+1)))
            result[group][kind]=dict(n=len(q),pairs=len(paired),single=sum(t['correct']for t in q),
                order=sum(x['coordinate']<y['coordinate']for x,y in paired),both=sum(x['correct']and y['correct']for x,y in paired),
                groups={f:sum(x['coordinate']<y['coordinate']for x,y in paired if x['family']==f)for f in sorted({s['family']for s in q})},
                cases=table)
    return result
if __name__=='__main__':
    c=axes();records=measure(c)
    result=grade(records)
    for group,data in result.items():
        for name,y in data.items():
            print(group,name,y['order'],y['pairs'],y['single'],y['n'],y['both'],[round(y['cases']['all'+str(i)]['along_donor'],3)for i in (16,24,32,36,39)])
    save(OUT/'readouts.json',dict(centers=c,observed=records,scores=result,notes='The donor projection rescales by actual donor-recipient differences without assuming the donor is correct. It is a slope through zero. The standard signed-margin analysis is primary. The classifier thresholds were estimated on the previous 80 training prompts. Lag and forced format are out-of-distribution diagnostics.'))
