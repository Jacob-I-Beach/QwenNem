"""Recompute action scores, portability and replication on saved evidence only."""
import statistics,math,itertools,collections
import course
def summarize_native(native,course_data):
    stats={}
    for arm,rows in native.items():
        groups={}
        for group,idx in [('client',list(range(0,32,2))),('other',list(range(1,32,2))),('all',list(range(32)))]:
            openers=[r['positions'][0][3]==course.TOKEN for r in (rows[i]for i in idx)]
            needed=[course_data['rows'][i]['required'] for i in idx]
            starts=[(r['id'],r['positions'][0][3],round(r['positions'][0][4],6))for r in (rows[i]for i in idx)]
            scores=[t for i in idx for t in rows[i]['positions']]
            groups[group]=dict(n=len(idx),right=sum(a==b for a,b in zip(openers,needed)),
                needed=sum(needed),required=sum(a and b for a,b in zip(openers,needed)),extra=sum(a and not b for a,b in zip(openers,needed)),
                hits=sum(t[2]==t[3]for t in scores),tokens=len(scores),nll=round(statistics.mean(t[4]for t in scores),6),
                initial=[list(s)for s in starts])
        groups['switches']=[course_data['rows'][i]['name']for i in range(0,32,2) if (rows[i]['positions'][0][3]==course.TOKEN)!=(rows[i+1]['positions'][0][3]==course.TOKEN)]
        stats[arm]=groups
    return stats
def sign_flip(pairs):
    vals=[abs(v) for v in pairs if v]
    if not vals:return 1.
    observed=abs(sum(pairs))
    dist={0:1}
    for val in vals:
        nxt=collections.Counter()
        for a,b in dist.items():nxt[a-val]+=b;nxt[a+val]+=b
        dist=nxt
    return round(sum(v for k,v in dist.items()if abs(k)>=observed)/2**len(vals),6)
def experiments(obs):
    studies={}
    def subset(arm,kind):
        return [r for r in obs if r['arm']==arm and (r['index']<=32 if kind=='solve'else r['domain']=='Tools')]
    for x,y,kind in [('base','frozen','solve'),('base','varied','solve'),('frozen','varied','solve'),('base','varied','tools'),('base','single','tools'),('single','varied','tools')]:
        a,b=subset(x,kind),subset(y,kind);data=[]
        assert len(a)==len(b)
        for left,right in zip(a,b):
            assert left['index']==right['index'] and left['wires'][0]==right['wires'][0]
            before=left['usage'][0];after=right['usage'][0]
            data.append(dict(family=left['family'],item=left['id'],index=left['index'],saved=left['ms']-right['ms'],
                delta=int(right['passed'])-int(left['passed']),core=int(right['core'])-int(left['core']),
                route=int(right['route'])-int(left['route']),shared=right['passed'] and left['passed'],both=right['core'] and left['core'],
                same_cache=before['cached_tokens']==after['cached_tokens'],effort=right['effort'],layout=right['order']))
        largest=max(data,key=lambda v:abs(v['saved']))
        def by_family(metric):return [sum(z[metric]for z in data if z['family']==f)for f in sorted(set(z['family']for z in data))]
        info=dict(same_cache=sum(z['same_cache']for z in data),n=len(a),time_saved=sum(v['saved']for v in data),
                  median_saved=statistics.median(v['saved']for v in data),max_swing=largest['item'],max_ms=largest['saved'],
                  wins_unchanged_core=sum(bool(v['both']) and v['delta']>0 for v in data),
                  two_sided_sign_flip={k:sign_flip(by_family(k))for k in ('delta','core','route')})
        if kind=='tools':
            deltas={}
            for effort,layout in itertools.product(('high','none'),('0123','2301')):
                g=[v for v in data if v['effort']==effort and v['layout']==layout]
                deltas[effort+'-'+layout]={metric:sum(v[metric]for v in g)for metric in ('route','core','delta','saved')}
            info['by_slice']=deltas
        studies[x+'-'+y+'-'+kind]=info
    return studies
