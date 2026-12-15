"""Second implementation of the finite-label checks from rendered text, independent of template parameters."""
from paths19 import *
import collections
def verdict(x):
    y=x['messages'][0]['content']
    def parse(p):
        m=re.search(p,y);assert m,(p,x['id'])
        return m.groups()
    def ints(p):return list(map(int,parse(p)))
    k=x['kind']
    if k=='selector':return 'confirmed clay' in y
    if k=='version':a,b=ints(r'on revision k(\d+).*ship is k(\d+)');return a==b
    if k=='inspector':
        p,q=ints(r'in \[(\d+), (\d+)\]');count=0
        if p:
            if q!=p:count+=1
        return count==1
    if k=='tally':
        total,n=ints(r'recorded (\d+) walkers .*? (\d+) people left')
        if 'before'in y:total-=n
        return f'is {total}.'in y
    if k=='gate':return 'manager signed the same final copy.'in y
    if k=='crossing':
        n,t=ints(r'There are (\d+) tags.*?needs (\d+) tags')
        return (n-1)//t>=3
    if k=='cutoff':
        a,b=ints(r'as of June (\d+).*?issued on June (\d+)')
        return b<=a
    if k=='wildlife':return 'four surveyed trails.' in y
    if k=='ticket':return 'pending without a signature'not in y
    if k=='metric':
        a,u,v=parse(r'edge is (\d+) (\w+)\..*?measures (\d+) millimetres'.replace('.*?',r'[\s\S]*?'))
        return int(a)*{'cm':10,'mm':1}[u]==int(v)
    if k=='ceramics':
        peak,threshold=ints(r'peak of (\d+).*?threshold is (\d+)')
        return peak-threshold>=1
    if k=='citation':return 'sole source'not in y
    if k=='freight':
        limit,remaining=ints(r'limit of (\d+).*?Cargo weighs (\d+)')
        return remaining<=limit-1
    if k=='translation':
        th,claimed=ints(r'commence à (\d+) h[\s\S]*?begins at (\d+):00')
        return th==claimed
    raise KeyError(k)
def audit(rows):
    yes=0;count=collections.Counter();ids=set()
    for x in rows:
        assert x['id']not in ids;ids.add(x['id'])
        if x['split']=='retention':continue
        y=x['messages'][0]['content'];assert verdict(x)==x['claim_true']
        positive=any(z in y for z in ('Is the claim established','Can we confirm','Can I rely'))
        expect=positive==verdict(x)
        if 'for yes and'in y:
            yes_id,no_id=re.search(r'Use ([AB]) for yes and ([AB]) for no',y).groups()
        else:yes_id,no_id='Yes','No'
        assert x['labels']==([yes_id,no_id]if expect else[no_id,yes_id])
        count[x['split']]+=1;yes+=expect
    return dict(rows=len(rows),verified=sum(count.values()),yes=yes,counts=dict(count))
if __name__=='__main__':
    import lessons19
    d=audit(sum(lessons19.bank().values(),[]));print(d);save(OUT/'oracle.json',d)
