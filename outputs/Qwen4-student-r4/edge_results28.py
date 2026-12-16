"""Summarize frozen-prefix forced logits independently of the actual transfer score."""
from pathlib import Path
import collections,json,statistics,math
def assess(root):
    read=lambda n:json.loads((root/n).read_bytes())
    bank=read('test-inputs.json')['subjects']
    data=read('edge-suffix.json')
    answer={};control={};individual={}
    for name in ['r3','upper','r4','upper-rounded','r4-rounded']:
        t=name.split('-')[0];rows=data[name]
        logs={(v['id'],v['mode']):v for i in range(3)for v in read(f'transfer/{i}{t}.json')['rows']}
        assert len(rows)==160
        pairs=[]
        for k,c in bank.items():
            for i,key in enumerate(['target-first','target-last']):
                y=rows['e'+k+str(i)]['source'];v=logs[k,key]
                pairs.append((y['gap'],v['direct'],i,c['target'],y['top']==y['right'],y['top']==y['foil']))
        def describe(q):
            return dict(n=len(q),positive=sum(v[0]>0 for v in q),ties=sum(v[0]==0 for v in q),
             mean=statistics.mean(v[0]for v in q),target_top=sum(v[4]for v in q),rival_top=sum(v[5]for v in q),
             paired_overturn=sum(v[0]>0 and not v[1]for v in q),nonpositive_yet_pass=sum(v[0]<=0 and v[1]for v in q))
        stats={'both':describe(pairs)}
        for at,tags in [(2,['first','last']),(3,['local','public'])]:
            for i,s in enumerate(tags):stats[s]=describe([x for x in pairs if x[at]==i])
        for key in ['newline','close']:
            pts=[q[key]for q in rows.values()if key in q]
            assert len(pts)==32
            stats[key]=dict(positive=sum(v['gap']>0 for v in pts),mean=statistics.mean(v['gap']for v in pts),
                            top=sum(v['top']==v['right']for v in pts),stop=sum(v['top']==v['foil']for v in pts))
        answer[name]=stats
    for k in ['a040','a041']:
        individual[k]={}
        for t in ['r3','upper','r4']:
            v=read(f'edge/{k}-{t}.json')
            seq=v['expected'];actual=v['native']['argmax'];top=v['native']['top5']
            assert len(seq)==len(actual)==len(top)
            assert v['differences']==[i for i,(q,p)in enumerate(zip(seq,actual))if q!=p]
            assert seq[-3:]==[198,248059,248046]
            if t!='r3':assert v['weights']==read('exports/'+t+'.json')['file']
            points={}
            for i,question in [(-3,'newline'),(-2,'close')]:
                p=dict(top[i]);assert actual[i]==top[i][0][0]
                points[question]=dict(expected=seq[i],top=actual[i],expected_p=math.exp(p[seq[i]])if seq[i]in p else None,
                       stop_p=math.exp(p[248046])if 248046 in p else None,
                       suffix_gap=data[t][k][question]['gap'],rounded_gap=data.get(t+'-rounded',data[t])[k][question]['gap'])
            individual[k][t]=dict(first_error=v['differences'][0]if v['differences']else None,prompt=v['prompt'],**points)
        assert len({individual[k][t]['prompt']for t in individual[k]})==1
    for name in ['upper','r4']:
        comp={}
        for stage in ['source','newline','close']:
            par=[(v[stage]['gap'],data[name][k][stage]['gap'],data[name+'-rounded'][k][stage]['gap'])for k,v in data['r3'].items()if stage in v]
            comp[stage]=dict(n=len(par),help=sum(a<=0<b for a,b,c in par),hurt=sum(a>0>=b for a,b,c in par),
                        loss_at_rounding=sum(b>0>=c for a,b,c in par),gain_at_rounding=sum(b<=0<c for a,b,c in par),
                        mean_absolute_rounding=statistics.mean(abs(b-c)for a,b,c in par),mean_absolute_training=statistics.mean(abs(b-a)for a,b,c in par))
        control[name]=comp
    return dict(by_arm=answer,rounding=control,example=individual,scope='Post hoc, teacher-forced margins before a value divergence or tool delimiter. Rounded is a dequantized weight difference applied to the same BF16 parent. Native score steps with static placement and no draft decoding. The experiment cannot attribute all native differences to quantization. A probability absent from the top five is null.')
if __name__=='__main__':
    from base28 import OUT,save
    data=assess(OUT);save(OUT/'edge-results.json',data)
    print(data['example']['a040'],data['rounding'])
