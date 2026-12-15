"""Verify data for the first-action replay. The model never executes its selected actions here."""
from base9 import *
def check(points):
    p=read(OUT/'prefix-design.json')
    assert p['script']==sha(H/'prefix9.py')
    assert len(p['requests'])==len(points)==12
    for i,(z,d)in enumerate(zip(points,p['requests'])):
        assert i==z['step'] and all(z[k]==v for k,v in d.items())
    pairs=[]
    for i in range(4):
        a,b=points[i],points[7-i]
        assert a['sha256']==b['sha256']and a['group']==b['group']=='label'
        pairs.append(dict(variant=i,same_action=a['actions']==b['actions'],both_correct=a['exact']and b['exact'],tokens=[a['tokens'],b['tokens']],cached=[a['cached'],b['cached']]))
    return dict(pairs=pairs,direct_hits=sum(z['exact']for z in points[:8]),record_moves=sum(z['read_move']for z in points[8:]),changed_actions=sum(not z['same_action']for z in pairs),
     limits='Tool names were recorded without executing them. The two prompts are a direct question and a named-record diagnostic. Path changes, runtime state, and cache ordering cannot be cleanly separated by these 12 observations. An exact-repeat disagreement rules out the path alone as a deterministic explanation.')
if __name__=='__main__':
    raw=[read(p)for p in sorted((H/'first').glob('*.json'))]
    res=check(raw);print(res)
    save(OUT/'prefix-results.json',dict(rows=raw,stats=res))
