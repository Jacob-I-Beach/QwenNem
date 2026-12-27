"""Postselection experiment, full per-token results retained."""
from statistics import mean
def stats(r,prompts):
    out={}
    for tag,rows in [('fit',r[:12]),('validation',r[12:])]:
        parts=[x['positions']for x in rows]
        full=[p for s in parts for p in s]
        tools=[x for x in rows if x['id']in prompts]
        want=[v for v in tools if v['positions'][0][2]==248058]
        other=[v for v in tools if v['positions'][0][2]!=248058]
        out[tag]=dict(macro=mean(mean(q[4]for q in s)for s in parts),micro=mean(x[4]for x in full),correct=sum(q[3]==q[2]for q in full),
            n=len(full),positive=sum(r['positions'][0][3]==248058 for r in want),negative=sum(r['positions'][0][3]==248058 for r in other),
            wanted=len(want),not_needed=len(other),
            starts={r['id']:dict(expected=r['positions'][0][2],top=r['positions'][0][3],nll=r['positions'][0][4])for r in tools})
    return out
def summary(pack,splits,plan):
    tools=[r['id']for r in plan['fit']+plan['validation']if r['tools']]
    report={k:stats(r,tools)for k,r in {**pack['native'],**splits['native']}.items()}
    extra={}
    for tag in ['fit','validation']:
        base=report['original'][tag]['macro']
        gain={k:base-r[tag]['macro']for k,r in report.items()}
        extra[tag]=dict(deltas=gain,interaction=gain['adaptive']-gain['lower']-gain['upper'])
    return dict(summary=report,interactions=extra)
if __name__=='__main__':
    from local import *
    base=read(KIT/'native.json')
    splits=dict(native={},traces=[])
    for label in ['upper','lower','small','back']:
        path=RUN/('split-'+label)
        values=rows(path/'index.jsonl')
        stored=base['native']['original']
        assert len(values)==len(stored)
        b=[]
        for inp,expected in zip(values,stored):
            assert digest(inp['tokens'])==expected['tokens_digest'] and inp['id']==expected['id']
            b.append(dict(expected,positions=inp['positions']))
        if label=='back':assert b==stored and sha(path/'index.jsonl')==sha(RUN/'original/index.jsonl')
        splits['native'][label]=b
        splits['traces'].append(read(path/'receipt.json'))
    write(KIT/'split-records.json',splits)
    report=summary(base,splits,read(ROOT/'plan.json'));write(KIT/'components.json',report)
    for k,v in report['summary'].items():
        print(k,[(round(z['macro'],4),z['correct'],z['positive'],z['negative'])for z in v.values()])
    print(report['interactions'])
