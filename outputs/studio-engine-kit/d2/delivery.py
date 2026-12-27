"""Offline whole-project evaluation and paired uncertainty estimates."""
import collections,json,hashlib,random,statistics,re
from collections import Counter
import grader,projects
def blind_id(k,text):return hashlib.sha256(json.dumps([k,text],ensure_ascii=False).encode()).hexdigest()[:10]
def outcome(row,c,review):
    applied=row['applied']
    calls=[x['id']if x['hit']else 'wrong' for x in row['actions']]
    correct=calls==([c['lookup']]if c['lookup']else [])
    key=blind_id(c['id'],row['answer'])
    if not row['answer']:
        label,why='absent','No final answer.'
    elif c['area']=='Database':
        ok=sum(b['ok']for b in row['tests'])
        label='pass'if ok==6 else 'wrong'
        why=str(ok)+' of six unseen database fixtures passed.'
    elif c['id']=='missing':
        label='pass'if row['answer']=='9'else ('format'if re.match(r'^\W*9\b',row['answer'])else'wrong')
        why='Exact numeral required.'
    elif c['id']=='short':
        label='pass'if row['answer']==c['target']else ('format'if c['target']in row['answer']else'wrong')
        why='Only the corrected sentence was requested.'
    else:
        label,why=review[key]
    assert label in ('pass','wrong','support','format','absent')
    core=label in ('pass','support','format')
    clean=label=='pass' and correct and row['usage'][-1]['finish']=='stop'
    return dict(key=key,grade=label,note=why,meaning=core,supported=label in ('pass','format'),route=correct,complete=clean,passed=clean and row['ms']<=90000)
def counts(rows):
    rows=list(rows)
    wall=[x['ms']/1000 for x in rows];success=sum(r['passed']for r in rows)
    charged=sum(min(90,t)for t in wall)
    return dict(n=len(rows),passed=success,meaning=sum(r['meaning']for r in rows),
        supported=sum(r['supported']for r in rows),complete=sum(r['complete']for r in rows),right_route=sum(r['route']for r in rows if r['area']=='Authority'),
        calls=sum(len(r['actions'])for r in rows),format=sum(r['grade']=='format'for r in rows),support=sum(r['grade']=='support'for r in rows),limits=sum(r['usage'][-1]['finish']=='length'for r in rows),brief_ok=sum(r['applied']for r in rows),brief_calls=sum(r['mode']=='brief'for r in rows),
        wall=round(sum(wall),3),median=round(statistics.median(wall),3),p90=sorted(wall)[(len(wall)*9-1)//10],charged=round(charged,3),jobs_per_min=round(success*60/charged,4),
        requests=sum(len(r['usage'])for r in rows),generated=sum(u['completion_tokens']for r in rows for u in r['usage']))
def match(sets,a,b):
    xs,ys=sets[a],sets[b]
    wins=[k for k in xs if ys[k]['passed']and not xs[k]['passed']]
    losses=[k for k in xs if xs[k]['passed']and not ys[k]['passed']]
    by=collections.defaultdict(list)
    for k in xs:by[xs[k]['family']].append(int(ys[k]['passed'])-int(xs[k]['passed']))
    rng=random.Random(17072)
    groups=list(by.values())
    def run():
        selected=rng.choices(groups,k=len(groups))
        return 100*sum(sum(g)for g in selected)/sum(map(len,selected))
    samples=sorted(run()for _ in range(10000))
    return dict(wins=wins,losses=losses,delta=len(wins)-len(losses),
        interval_pp=[round(samples[249],2),round(samples[9749],2)],
        identical=sum(xs[k]['answer']==ys[k]['answer'] for k in xs))
def summarize(data):
    results={};armdata={}
    for a in ['base','active']:
        for b in ['direct','brief']:
            label=a+'-'+b
            armdata[label]={r['id']:r for r in data if r['arm']==a and r['mode']==b}
            rows=list(armdata[label].values());metrics=counts(rows)
            pairset=sorted(set(x['family'] for x in rows if x['area']!='Retention'))
            metrics['pairs']=[k for k in pairset if all(r['passed']for r in rows if r['family']==k)]
            metrics['areas']={g:counts([r for r in rows if r['area']==g])for g in ['Sampling','Database','Claims','Authority','Retention']}
            results[label]=metrics
    comparisons={}
    for a,b in [('base-direct','active-direct'),('base-brief','active-brief'),('base-direct','base-brief'),('active-direct','active-brief'),('base-direct','active-brief')]:
        comparisons[a+'_vs_'+b]=match(armdata,a,b)
    return dict(arms=results,comparisons=comparisons,interaction=comparisons['base-brief_vs_active-brief']['delta']-comparisons['base-direct_vs_active-direct']['delta'])
def templates():
    return {c['id']:c for c in projects.spec}
def load_review(t):
    return {line.split()[0]:line.split(' ',2)[1:]for line in t.splitlines()if line.strip()}
if __name__=='__main__':
    from local import *
    audience=sys.argv[1]
    vals=[];blind={}
    cases=templates()
    for arm in ['base','active']:
        for file in sorted((ROOT/(audience+arm)/'results').glob('*.json')):
            row=read(file)
            vals.append(dict(arm=arm,**row))
            if row['area']!='Database' and row['id'] not in ('short','missing')and row['answer']:
                blind[blind_id(row['id'],row['answer'])]=dict(id=row['id'],answer=row['answer'])
    if sys.argv[2]=='blind':
        write(ROOT/'blind.json',dict(sorted(blind.items())))
        print(len(blind),'unique text answers',len(vals),'jobs')
    else:
        review=load_review((ROOT/'reviews.txt').read_text('utf8'))
        assert len(vals)==112 and set(review)==set(blind)
        records=[dict(v,**outcome(v,cases[v['id']],review))for v in vals]
        write(KIT/'observations.json',records)
        result=summarize(records)
        write(KIT/'results.json',result)
        print([(k,r['passed'],r['meaning'],r['wall'],len(r['pairs']))for k,r in result['arms'].items()])
        print(result['comparisons'])
