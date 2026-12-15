"""Repeat the frozen readout without fitting on the new prompts."""
from paths16 import *
import counter16 as cf,lab16 as lab
import probe16 as probe
from fit16 import binding,assess
import numpy as np
def score():
    base=probe.Data(H/'runs/learning/base');second=probe.Data(H/'runs/binding/noop')
    train=read(OUT/'learning.json');items=cf.make()
    assert [r['id']for r in items]==[r['id']for r in second.logs]
    bank=train+items;reports={}
    for kind in ['quantity','decision']:
        ind=[i for i,q in enumerate(bank)if q['kind']==kind]
        cases={}
        for layer in ['tokens','lexical']+[8,16,24,32,35,37,38,39]:
            for name in (['reference']if isinstance(layer,str)else ['input','routing','shared']):
                x=probe.matrix(base,second,bank,layer,name)
                result=probe.measure(bank,ind,x)
                cases[str(layer)+'-'+name]=result['transfer']
        key='24-shared'if kind=='quantity'else '24-input'
        primary=cases[key]
        groups={}
        logs=second.logs
        pairs=[]
        for i in range(0,len(items),2):
            if items[i]['kind']!=kind:continue
            p=items[i]['pair'];fam=items[i]['family']
            s=next(row['score']for row in primary['rows']if row['pair']==p)
            a,b=logs[i:i+2]
            eq=a['tokens']==b['tokens']
            pairs.append(dict(name=p,subtype=fam,tokens=[a['tokens'],b['tokens']],equal=eq,ordered=s>1.e-9))
            t=groups.setdefault(fam,dict(n=0,equal=0,ordered=0,matched_ordered=0))
            t['n']+=1;t['equal']+=int(eq);t['ordered']+=int(s>1.e-9);t['matched_ordered']+=int(eq and s>1.e-9)
        sub=[j for j,t in enumerate(items)if t['kind']==kind]
        enough=sum(p['equal']for p in pairs)>=14 and sum(p['equal']and p['ordered']for p in pairs)>=12
        reports[kind]=dict(primary=key,groups=groups,pairs=pairs,probes=cases,advance=enough,
           native=assess([logs[j]for j in sub],[items[j]for j in sub]))
    return reports
def run():
    assert cf.plan()==sha(OUT/'counter-plan.json')
    items=cf.make()
    save(OUT/'counter-inputs.json',items)
    with lab.st.reserve('binding')as root:lab.invoke(root,'noop',items,features=True,binding=binding('noop'))
    reports=score();save(OUT/'counter-results.json',reports)
    for k,v in reports.items():
        s=v['probes'][v['primary']];print(k,s['positive'],s['both'],v['groups'],'advance',v['advance'],flush=True)
if __name__=='__main__':run()
