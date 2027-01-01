"""Regrade the paired tasks with a separate first-choice sensitivity check.
The original score stays the primary contract, even if the choice is clear.
"""
from collections import Counter, defaultdict
import math,re
from decision import load

def first(reply):
    ans=reply.strip()
    f=re.match(r'^(?:\*\*)?([ABC])(?:\*\*)?(?=$|[\s.):-])', ans)
    return f[1] if f else None

def summary(items):
    tasks={x['id']:x for x in load('panel.json')}
    out={}
    for arm in dict.fromkeys(r['arm']for r in items):
        group=[v for v in items if v['arm']==arm]
        ok=set();leaders=set();raw=set();words=0
        for x in group:
            task=tasks[x['id']];key=x['id']
            words+=len(x['answer'].split())
            if x['metrics']['correct']:ok.add(key)
            if x['metrics']['literal']:raw.add(key)
            if x['finish']=='stop' and first(x['answer'])==task['expected']:leaders.add(key)
        def families(hits):
            return sum(v==3 for v in Counter(tasks[key]['family'] for key in hits).values())
        complete={z['id'] for z in group}
        out[arm]=dict(n=len(group),normalized=len(ok),literal=len(raw),leading=len(leaders),
            whole=families(ok),whole_first=families(leaders),seconds=round(sum(z['wall_ms']for z in group)/1000,3),
            generated=sum(z['generated']for z in group),not_usable=sorted(complete-ok),
            wrong_first=sorted(complete-leaders),stops=dict(Counter(z['finish']for z in group)))
    if 'base' in out:
        for arm,info in out.items():
            lost=set(out['base']['not_usable']);newlost=set(info['not_usable'])
            info.update(gained=sorted(lost-newlost),lost=sorted(newlost-lost))
    return out

if __name__=='__main__':
    for name,values in load('choices.json').items():
        print(name)
        for arm,record in summary(values).items():print(arm,record)
