"""Do the interventions survive end-to-end generation? Off-line scoring."""
from paths16 import *
from collections import Counter
MODES=['stock','noop','learned','direction']
def stripped(s):
    return s.strip().strip('*. _\n"'+chr(96)+"'").strip().casefold()
def answer(r,t):
    a=r['text'];y=t['target']
    ok=r['stop']=='stop'and stripped(a)==stripped(y)
    return dict(id=t['id'],ok=ok,exact=ok and a.strip()==y,seconds=r['wall_s'],tokens=r['out'],reply=r['reply_sha'],cap=r['stop']=='length')
def group(sub,rows):
    cases={t['id']:t for t in sub}
    d=[r for r in rows if r['id']in cases]
    assert len(cases)==len(d)
    pairs={}
    for r in d:
        k=cases[r['id']]['pair']
        if k is not None:pairs.setdefault(k,[]).append(r['ok'])
    assert all(len(v)==2 for v in pairs.values())
    n=sum(z['ok']for z in d);sec=sum(z['seconds']for z in d)
    return dict(correct=n,n=len(d),literal=sum(z['exact']for z in d),caps=sum(z['cap']for z in d),tokens=sum(z['tokens']for z in d),
       both=sum(all(v)for v in pairs.values()),total_pairs=len(pairs),by_family={family:sum(r['ok']for r in d if cases[r['id']]['family']==family)for family in sorted({x['family']for x in sub})},
       by_task={k:sum(r['ok']for r in d if cases[r['id']]['kind']==k)for k in sorted({x['kind']for x in sub})},seconds=sec,rate=n*60/sec,misses=[r['id']for r in d if not r['ok']])
def compare(d,e,sub):
    keys=[q['id']for q in sub]
    return dict(gained=[k for k in keys if e[k]['ok']and not d[k]['ok']],lost=[k for k in keys if not e[k]['ok']and d[k]['ok']],
               equal_replies=sum(e[k]['reply']==d[k]['reply']for k in keys),n=len(keys))
def bootstrap(answers,sub):
    import random
    # Resample template families, not individual paraphrases.
    rng=random.Random(62098)
    diffs={}
    for x in sub:
        k=x['id'];diffs.setdefault(x['family'],[]).append(int(answers['learned'][k]['ok'])-int(answers['noop'][k]['ok']))
    keys=sorted(diffs)
    values=[]
    for i in range(5000):
        block=[x for k in rng.choices(keys,k=len(keys))for x in diffs[k]]
        values.append(sum(block)/len(block))
    values.sort()
    return dict(groups=len(diffs),min025=values[125],max975=values[4874],note='Descriptive percentile interval over these template families, with one run per condition. It does not cover other samplers or the population of user tasks.')
def summarize(prefix='answers'):
    items=read(OUT/'transfer-inputs.json');ids={q['id']:q for q in items}
    cohorts={label:[q for q in items if q['split']==label]for label in ['transfer','format','retention']}
    totals={};matrix={};deltas={}
    for tag in MODES:
        q=read(OUT/(prefix+'-'+tag+'.json'))
        rows=[answer(r,ids[r['id']])for r in q['rows'][1:]]
        matrix[tag]={r['id']:r for r in rows}
        totals[tag]={k:group(v,rows)for k,v in cohorts.items()}
        totals[tag]['all']=group(items,rows)
    for tag in ['learned','direction','stock']:
        deltas[tag]={k:compare(matrix['noop'],matrix[tag],s)for k,s in {**cohorts,'all':items}.items()}
    b,t,h=[totals[k]['transfer']for k in ['noop','learned','direction']]
    gates=dict(answers=t['correct']-b['correct']>=4,pairs=t['both']-b['both']>=2,better_than_direction=t['correct']>h['correct'],
        quantity=t['by_task']['quantity']>b['by_task']['quantity'],decision=t['by_task']['decision']>b['by_task']['decision'])
    for k in ('format','retention'):gates[k]=totals['learned'][k]['correct']>=totals['noop'][k]['correct']-1
    return dict(table=totals,matrix=matrix,change=deltas,gates=gates,advance=all(gates.values()),interval=bootstrap(matrix,cohorts['transfer']))
if __name__=='__main__':
    info=summarize();save(OUT/'outcomes.json',info)
    print('Matched results')
    for name,d in info['table'].items():print(name,[(t,v['correct'],v['both'],round(v['seconds'],1),v['caps'])for t,v in d.items()])
    print(info['gates'],info['interval'])
    for k,v in info['change'].items():print(k,v['transfer'])
