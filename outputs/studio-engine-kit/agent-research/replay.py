"""Re-score existing public D0 and D3 attempts. Python standard library only.
Does not open a model, a network connection, user files or a database."""
import json,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
def source(f):
    return json.loads((ROOT.parent/f).read_bytes())
def fingerprint(f):
    return hashlib.sha256((ROOT.parent/f).read_bytes()).hexdigest()
def compare(conditions, verdict):
    groups={model:{r['id'] for r in runs if verdict(r)} for model,runs in conditions.items()}
    ids={k:{r['id']for r in runs} for k,runs in conditions.items()}
    names=list(conditions)
    assert len({frozenset(v)for v in ids.values()})==1
    for name in names:assert len(conditions[name])==len(ids[name])
    all_ids=ids[names[0]]
    possible=set.union(*groups.values())
    a=groups[names[0]]
    return dict(n=len(all_ids),scores={k:len(s)for k,s in groups.items()},any=len(possible),all=len(set.intersection(*groups.values())),
        newly_possible=sorted(possible-a),unresolved=sorted(all_ids-possible),
        delta={n:dict(gained=sorted(g-a),lost=sorted(a-g))for n,g in groups.items()if n!=names[0]})
def passes(r,limit,format_needed,allow_extra):
    has_input=r['request_right'] if r['needed'] else True
    execution=r['route'] or (allow_extra and has_input)
    good=r['contract'] if format_needed else r['supported']
    return bool(r['stop']and r['ms']<=limit*1000 and good and execution)
def run():
    early=source('d0/observations.json');d3=source('d3/responses.json')
    assert len(early)==112 and len(d3)==252
    assert all((r['complete']and r['ms']<=90000)==r['on_time'] for r in early)
    assert all(passes(r,90,True,False)==r['passed']for r in d3)
    groups={x:[r for r in early if r['arm']==x]for x in 'ABCD'}
    common=set.intersection(*[{r['id']for r in g}for g in groups.values()])
    assert len(common)==24
    early_tests={'entire':{k:groups[k]for k in 'AD'},
                 'packets':{k:[r for r in groups[k]if r['id']in common]for k in 'ADBC'}}
    d0={n:{field:compare(arms,lambda r:r[field])for field in ['core','on_time']}for n,arms in early_tests.items()}
    a,b,c='base','frozen','varied'
    main={k:[r for r in d3 if r['arm']==k and r['index']<=32] for k in [a,b,c]}
    routes={k:[r for r in d3 if r['arm']==k and r['domain']=='Tools'] for k in [a,b,'single',c]}
    assert all(len(v)==32 for v in main.values()) and all(len(v)==48 for v in routes.values())
    assert len(set(tuple((v['index'],v['wires'][0]) for v in g) for g in routes.values()))==1
    oracle={field:compare(main,lambda r:r[field])for field in ['core','passed','supported']}
    for name in (a,b,c):
        rows=main[name];assert [r['index'] for r in rows]==list(range(1,33))
    sensitivity={}
    for limit in [5,10,15,30,60,90,120]:
        for require in (True,False):
            for extra in (True,False):
                k=f'{limit}-{int(require)}-{int(extra)}'
                sensitivity[k]=compare(main,lambda r:passes(r,limit,require,extra))
    outcomes={}
    for k,ts in routes.items():
        x={}
        for effort in ('high','none','both'):
            s=[r for r in ts if r['effort']==effort or effort=='both']
            summary={}
            for role,rows in [('need',[r for r in s if r['needed']]),
                              ('choice',[r for r in s if r['id']in ('caption1','orchard1')]),
                              ('given',[r for r in s if r['id']in ('seating1','valve1','freight1','kiln1')])]:
                summary[role]=dict(n=len(rows),read=sum(r['read']for r in rows),
                    correct_route=sum(r['route'] for r in rows),core=sum(r['core'] for r in rows),pass_count=sum(r['passed']for r in rows),
                    ms=sum(r['ms']for r in rows),actions=sum(len(r['actions'])for r in rows))
            assert sum(v['n']for v in summary.values())==len(s)
            x[effort]=summary
        x['unchanged_actions']=sum(i['actions']==j['actions']for i,j in zip(routes[a],ts,strict=True))
        by_condition={f"{e}-{order}":[r for r in ts if r['order']==order and r['effort']==e]for e in ('high','none')for order in ('0123','2301')}
        x['consistent']=compare(by_condition,lambda r:r['passed'])
        outcomes[k]=x
    rows=[]
    for m,v in main.items():
        for r in v:
            rows.append({f:r[f]for f in ('id','arm','domain','ms','family','grade','core','supported','contract','stop','needed','read','request_right','route','passed','index')})
    return dict(provenance={f:fingerprint(f)for f in ['d0/observations.json','d3/responses.json']},
        d0=d0,d3=oracle,scopes=sensitivity,roles=outcomes,rows=rows)
if __name__=='__main__':
    v=run()
    for k,g in v['d0'].items():
        for m,o in g.items():print('D0',k,m,o['scores'],o['any'],o['all'])
    for key,x in v['d3'].items():print('D3',key,x['scores'],x['any'],x['all'],x['unresolved'])
