"""Paired outcomes by project. All times in the source records are milliseconds."""
from collections import Counter
from statistics import median
from random import Random
import math

def totals(rows):
    r=list(rows)
    n=len(r)
    durations=sorted(x['ms']for x in r)
    cost=sum(min(90000,x['ms']) for x in r)
    core=sum(x['core']for x in r)
    supplied=sum(x['complete']for x in r)
    yes=sum(x['on_time']for x in r)
    return dict(n=n,core=core,complete=supplied,on_time=yes,late=supplied-yes,
                within_30=sum(x['complete'] and x['ms']<=30000 for x in r),
                within_60=sum(x['complete'] and x['ms']<=60000 for x in r),
                mean_s=round(sum(durations)/n/1000,2),median_s=round(median(durations)/1000,2),
                p90_s=round(durations[math.ceil(.9*n)-1]/1000,2),
                wall_s=round(sum(durations)/1000,2),charged_s=round(cost/1000,2),
                credited_per_min=round(yes*60000/cost,3) if cost else 0,
                complete_per_min=round(supplied*60000/max(1,sum(durations)),3),
                calls=sum(len(t['actions']) for x in r for t in x['turns']),
                approvals=sum(len(t['approvals'])for x in r for t in x['turns']),
                required=sum(x['ask']=='necessary' for x in r),
                avoidable=sum(x['ask']=='avoidable' for x in r),
                requests=sum(len(t['usage']) for x in r for t in x['turns']),
                format_only=sum(x['category']=='format' for x in r),
                output=sum(u['completion_tokens'] for x in r for t in x['turns'] for u in t['usage']))

def paired(rows,a,b,metric):
    aa={x['id']:x[metric]for x in rows if x['arm']==a}
    bb={x['id']:x[metric]for x in rows if x['arm']==b}
    names=sorted(aa.keys()&bb.keys())
    n=len(names)
    saved=[k for k in names if bb[k]and not aa[k]]
    lost=[k for k in names if aa[k]and not bb[k]]
    diffs=[int(bb[k])-int(aa[k]) for k in names]
    rng=Random(731)
    pts=sorted(round(sum(rng.choices(diffs,k=n))*100/n,2)for _ in range(10000))
    return dict(n=n,delta_pp=round(100*sum(diffs)/n,2),gained=saved,lost=lost,interval=[pts[249],pts[9749]])

def summary(tasks,rows):
    packets={c['id']for c in tasks if c['rows']}
    allview={a:totals(r for r in rows if r['arm']==a) for a in 'AD'}
    part={a:totals(r for r in rows if r['arm']==a and r['id'] in packets) for a in 'ABCD'}
    domains={g:{a:totals(r for r in rows if r['arm']==a and r['group']==g) for a in 'AD'} for g in dict.fromkeys(c['group']for c in tasks)}
    pairs={a+b:{m:paired(rows,a,b,m)for m in ('core','complete','on_time')}for a,b in ('AD','AB','CA','CB','CD')}
    cs=[r for r in rows if r['arm']=='C']
    by={c['id']:c for c in tasks}
    full=[r for r in cs if set(by[r['id']]['need']).issubset(r['rows'])]
    return dict(overall=allview,packet=part,domains=domains,pairs=pairs,
                search={'all_reference_rows':totals(full),'missing_reference_rows':totals([r for r in cs if r not in full])})
