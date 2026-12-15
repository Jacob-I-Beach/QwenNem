"""Independent read-only candidate validators. Callers must supply a complete typed contract.
No prompts, answer keys, file access, or user-specific defaults. Intervals use integer ticks.
"""
from bisect import bisect_right
from collections import defaultdict
import re

def integer(n,limit=10**12):
    if type(n)!=int or abs(n)>limit: raise ValueError('expected bounded integer')
    return n
def intervals(rows):
    if type(rows) not in (list,tuple) or len(rows)>2500:raise ValueError('expected short interval list')
    result=[]
    for a,b in rows:
        if integer(a)>=integer(b):raise ValueError('interval must have positive duration')
        result.append((a,b))
    return result
def overlap(first,second):
    """Duration in exactly one and both unions. Overlaps within the same stream count once."""
    delta=defaultdict(lambda:[0,0])
    for i,rows in enumerate((first,second)):
        for a,b in intervals(rows):
            delta[a][i]+=1
            delta[b][i]-=1
    values=[0,0,0];active=[0,0];at=None
    for time,op in sorted(delta.items()):
        if at is not None:
            values[int(active[0]>0)+int(active[1]>0)]+=time-at
        active[0]+=op[0];active[1]+=op[1];at=time
    return tuple(values[1:])
def schedule(jobs,limit,pause,proposal=None):
    """Maximum sum of nonnegative integer fees for one resource, one fixed break and at most limit bookings.
    A set with equal value is accepted even when the optimizer picked a different valid witness.
    """
    if type(jobs) not in (list,tuple) or len(jobs)>500:raise ValueError('schedule size')
    limit=integer(limit,100);pause=integer(pause)
    if min(limit,pause)<0:raise ValueError('negative count or changeover')
    lookup={}
    for name,start,end,fee in jobs:
        if type(name)!=str or not re.fullmatch(r'[A-Za-z0-9_-]{1,48}',name) or name in lookup:raise ValueError('invalid or repeated job ID')
        if integer(start)>=integer(end)or integer(fee)<0:raise ValueError('time or price out of domain')
        lookup[name]=(start,end,fee)
    order=sorted(lookup,key=lambda name:(lookup[name][1],name))
    ends=[lookup[j][1]for j in order]
    prefix=[[(0,())]*(1+limit)]
    for i,j in enumerate(order):
        start,end,fee=lookup[j]
        idx=bisect_right(ends,start-pause,0,i)
        row=[(0,())]
        for count in range(1,limit+1):
            v,ids=prefix[idx][count-1]
            old=prefix[-1][count]
            row.append(old if old[0]>=v+fee else (v+fee,ids+(j,)))
        prefix.append(row)
    maximum,best=prefix[-1][-1]
    result=dict(best_fee=maximum,one_optimum=list(best),decision='computed')
    if proposal is None:return result
    ids,total=proposal
    if (type(ids) not in (tuple,list) or len(ids)>limit or any(type(j)!=str or j not in lookup for j in ids) or len(set(ids))!=len(ids)
        or any(lookup[a][1]+pause>lookup[b][0]for a,b in zip(ids,ids[1:]))):
        result['decision']='infeasible'
    elif not type(total)==int or total!=sum(lookup[j][2]for j in ids):result['decision']='fee mismatch'
    elif total<maximum:result['decision']='dominated'
    else:result['decision']='optimal'
    return result
