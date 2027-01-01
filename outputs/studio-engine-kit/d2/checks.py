"""Mechanical checks for the paired evaluations."""
import json,statistics,math,hashlib
from collections import Counter
def mean(x):return statistics.mean(x)
def estimate(w):
    n2=math.fsum(v['actual2']for v in w.values());r2=math.fsum(v['base2']for v in w.values())
    d2=math.fsum(v['desired2']for v in w.values());dot=math.fsum(v['dot']for v in w.values())
    return dict(changed=sum(v['changed']for v in w.values()),scales=sum(v['scales']for v in w.values()),
                relative=math.sqrt(n2/r2),retained=dot/d2,cos=dot/math.sqrt(n2*d2),saved_error=1-math.fsum(v['error2']for v in w.values())/d2)
def signcheck(m):
    results=[]
    for part,key in [('base','original'),('active','adaptive')]:
        rows=m['native'][key];hi=m['reconstruction'][part]
        for rx,ry in zip(rows,hi,strict=True):
            assert rx['id']==ry['id']and len(rx['positions'])==len(ry['nll'])==len(ry['top'])==ry['count']
            assert abs(mean(ry['nll'])-ry['loss'])<1e-5
            assert len(rx['spans'])==len(rx['kinds'])
            tt=[(p,i) for i,(a,b)in enumerate(rx['spans'])for p in range(a,b)]
            assert [(p[0],p[1])for p in rx['positions']]==tt
            assert all(len(x)==6 and x[4]>=0 and math.isfinite(x[4])and x[5]>=0 for x in rx['positions'])
            assert ry['right']==sum(x[2]==y for x,y in zip(rx['positions'],ry['top']))
    for tag,row in m['native'].items():
        assert len(row)==24
        for a,b in zip(row,m['native']['original']):
            assert a['tokens_digest']==b['tokens_digest']and a['kinds']==b['kinds']and a['id']==b['id']
            assert [t[:3]for t in a['positions']]==[t[:3]for t in b['positions']]
    return True
def label_control(records):
    return [(r['id'],r['mode'],r['brief'],r['answer'],r['actions'],[(u['prompt_tokens'],u['completion_tokens'],u['finish'])for u in r['usage']])for r in records]
def rollstats(records):
    out={}
    for arm in ('base','active'):
        for effort in ('none','high'):
            found=[r for r in records if r['arm']==arm and r['effort']==effort]
            pos=[r for r in found if r['expected']]
            neg=[r for r in found if not r['expected']]
            assert len(pos)==len(neg)==3
            out[arm+'-'+effort]=dict(required=sum(r['match']for r in pos),unnecessary=sum(not r['match']for r in neg),
                actions=sum(r['match']for r in found),successful=sum(r['ok']for r in found),time_ms=sum(r['elapsed_ms']for r in found))
    return out
def by_layer(fit,q):
    data=[]
    for layer in range(32,40):
        subset={k:r for k,r in q['matrices'].items()if k.startswith(f'blk.{layer}.')}
        projects=[v for v in fit['shape'].values()if v['key']in subset]
        assert len(subset)==len(projects)==(6 if layer%4==3 else 3)
        data.append(dict(block=layer,gradient_fraction=mean(v['rank_eight_fraction']for v in projects),size=sum(v['parameters']for v in projects),**estimate(subset)))
    return data
def by_role(data):
    values={}
    for label,rows in data.items():
        tokens={}
        for section,start,end in [('fit',0,12),('validation',12,24)]:
            for typ in ('start','ending','inside'):
                vals=[]
                for r in rows[start:end]:
                    for ix,s,token,top,nll,gap in r['positions']:
                        a,b=r['spans'][s]
                        actual='start'if ix==a else ('ending' if ix==b-1 else 'inside')
                        if typ==actual:vals.append((token==top,nll))
                tokens[section+'-'+typ]=dict(n=len(vals),correct=sum(x[0]for x in vals),nll=mean(x[1]for x in vals))
        values[label]=tokens
    return values
