"""Estimate sensitivity to changing one routed expert's execution path. CPU only."""
from paths18 import *
import collections,csv
mean=statistics.fmean
def analyze(key):
    ds=read(OUT/(key+'.json'));meta,_,start,audit,end,again=ds['meta']
    assert start['mask']==end['mask'] and start['hash']==end['hash']and audit==again
    assert len(ds['data'])==24 and start['n']==sum(meta['slots']) and len(meta['slots'])==11
    records=[];ctl=0
    for u in ds['data']:
        assert u['base']==u['end']and len(u['rows'])==120
        q=u['base']
        for j,row in enumerate(u['rows']):
            i,rank,y=row['layer'],row['rank'],row['result']
            assert i==j//3 and rank==[0,7,8][j%3]
            rt=sorted(u['baseline_routes'][i],key=lambda z:-z[1]);ids={w[0] for w in rt}
            assert len(ids)==8
            inside=lambda e:bool(int(start['mask'][64*i+e//4],16)&(1<<(e%4)))
            assert inside(row['evict'])and not inside(row['load'])
            sel={row['evict'],row['load']}&ids
            if rank==8:
                assert not sel and y==q and not row['changes']
                ctl+=1;continue
            expert,weight,s=rt[rank]
            assert sel=={expert} and inside(expert)==(s>=0)
            assert all(h>i and c>0 for h,c in row['changes'])
            delta=y['margin']-q['margin']
            records.append(dict(id=u['id'],layer=i,rank=rank+1,expert=expert,weight=weight,direction='gpu-to-cpu'if s>=0 else'cpu-to-gpu',
             delta=delta,absolute=abs(delta),rms=y['drift'],changed=y['hash']!=q['hash'],flip=y['top']!=q['top'],
             correct=q['margin']>0,opposite=(q['margin']>0)!=(y['margin']>0),different_layers=len(row['changes']),rerouted=sum(v[1] for v in row['changes'])))
    def summary(records):
        return dict(n=len(records),**{a:sum(x[a] for x in records) for a in ['changed','flip','opposite']},
            route_flips=sum(x['rerouted']>0 for x in records),**{a:mean(x[a] for x in records)for a in ['weight','rms','absolute','different_layers','rerouted']},
            gpu_first=sum(x['direction']=='gpu-to-cpu' for x in records),max_delta=max(x['absolute']for x in records))
    layers={};ranks={}
    for r in (1,8):
        rr=[x for x in records if x['rank']==r]
        layers[str(r)]=[summary([x for x in rr if x['layer']==i])for i in range(40)]
        ranks[str(r)]=dict(all=summary(rr),bands=[summary([x for x in rr if x['layer']//10==i])for i in range(4)])
    return dict(controls=ctl,full_restorations=len(ds['data']),profiles=meta,bytes_checked=audit['size'],ranks=ranks,layers=layers),records
def masks():
    c,_=analyze('cal')
    grp=c['profiles']['pools']
    g=[[i for i in range(40)if grp[i]==p]for p in range(10)]
    assert all(len(l)==4 for l in g)
    top=sorted(i for members in g for i in sorted(members,key=lambda j:(-c['layers']['1'][j]['absolute'],j))[:2])
    return dict(high=top,low=sorted(set(range(40))-set(top)))
def main():
    a=masks()
    freeze(OUT/'layers.json',dict(**a,code=sha(H/'map18.py'),source=sha(OUT/'cal.json'),method='Top two per pool at rank 1 by mean absolute margin change. No replication rows.'))
    if not (OUT/'rep.json').exists():print(a);return
    result={};total=[]
    for k in ('cal','rep'):
        d,rs=analyze(k);result[k]=d;d['sensitivity']={}
        for sel,ls in a.items():
            d['sensitivity'][sel]=mean(d['layers']['1'][j]['absolute']for j in ls)
        def contrast(t):
            rows=[r for r in rs if r['id']in t]
            def avg(fn):return mean(x['absolute']for x in rows if fn(x['layer'],x['rank']))
            return dict(rank=avg(lambda i,r:r==1)-avg(lambda i,r:r==8),
              early=avg(lambda i,r:i<10 and r==1)-avg(lambda i,r:i>=30 and r==1),
              high=avg(lambda i,r:i in a['high'] and r==1)-avg(lambda i,r:i in a['low'] and r==1))
        cases=list(dict.fromkeys(x['id']for x in rs))
        d['pairs']=[contrast(cases[i:i+2])for i in range(0,24,2)]
        total.extend(dict(set=k,**v)for v in rs)
        print(k,d['sensitivity'],d['ranks']['1']['all'],d['ranks']['8']['all'])
    with (OUT/'switches.csv').open('w',encoding='utf8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(total[0]));w.writeheader();w.writerows(total)
    save(OUT/'map.json',result)
if __name__=='__main__':main()
