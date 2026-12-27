"""Offline primary grades. Text labels remain reviewable separately from execution."""
import collections,statistics,random,json,hashlib,math
from pathlib import Path
def counts(rows):
    r=list(rows);n=len(r)
    seconds=sum(x['ms']for x in r)*.001
    charged=sum(min(x['ms'],90000)for x in r)*.001
    ok=sum(x['passed']for x in r)
    return dict(n=n,core=sum(x['core']for x in r),supported=sum(x['supported']for x in r),route=sum(x['route']for x in r),
      passed=ok,within30=sum(x['passed']and x['ms']<=30000 for x in r),wall_s=round(seconds,3),
      median_s=round(statistics.median(x['ms']for x in r)*.001,3),jobs_min=round(ok*60/charged,3),
      requests=sum(len(x['usage'])for x in r),tokens=sum(b['completion_tokens']for x in r for b in x['usage']),
      calls=sum(len(x['calls'])for x in r),wrong=sum(x['tag']=='wrong' for x in r),support_failure=sum(x['tag']=='support'for x in r))
def compare(rows,a,b):
    sets=[{r['id']:r for r in rows if r['arm']==k}for k in [a,b]]
    ids=sorted(set(sets[0])&set(sets[1]))
    delta=[int(sets[1][k]['passed'])-int(sets[0][k]['passed'])for k in ids]
    rng=random.Random(541)
    samples=sorted(100*sum(rng.choices(delta,k=len(ids)))/len(ids)for _ in range(10000))
    return dict(n=len(ids),prior=counts(sets[0][k]for k in ids),later=counts(sets[1][k]for k in ids),wins=[k for k,d in zip(ids,delta)if d==1],losses=[k for k,d in zip(ids,delta)if d==-1],interval=[samples[249],samples[9749]])
def classify(r,task,tag,reason):
    gate=([v['code']if v['name']=='get_bulletin' and v['hit'] else 'invalid'for v in r['calls']]==([task['lookup']]if task['lookup']else []))
    code='tests'in r
    if code:
        tag='ok'if all(x['ok']for x in r['tests'])else'wrong'
    fact=tag in ['ok','format']
    clean=tag=='ok' and gate and r['finish']=='stop' and bool(r['reply'])
    return dict(**r,tag=tag,reason=reason,core=tag in ['ok','format','support'],supported=fact,route=gate,delivered=clean,passed=clean and r['ms']<=90000)
def summary(rows):
    rows0=[r for r in rows if r['arm']=='first']
    families=sorted({r['family']for r in rows0})
    def together(f,key):
        return all(r[key]for r in rows0 if r['family']==f)
    r=dict(first=counts(rows0),fresh=counts(r for r in rows if r['arm']=='fresh'),
        groups={k:counts(r for r in rows0 if r['group']==k)for k in ['Probability','SQL','Claims','Evidence']},
        comparisons={a+'-'+b:compare(rows,a,b)for a,b in [('first','method'),('first','retry'),('retry','method')]},
        complete_pairs={k:[f for f in families if together(f,k)]for k in ['core','passed']},
        scored_requests=sum(len(x['usage'])for x in rows))
    return r
def output(root):
    dest=root/'release'
    manifest=json.loads((root/'frozen.json').read_bytes());db={r['id']:r for r in manifest['records']}
    notes={int(line.split()[0]):line.split(' ',2)[1:]for line in (root/'reviews.txt').read_text('utf8').splitlines()if line}
    data=[]
    for i,p in enumerate(sorted((root/'runs').glob('*.json')),1):
        r=json.loads(p.read_bytes())
        assert manifest['schedule'][i-1]==[r['id'],r['arm']]
        tag,reason=notes.get(i,('sql','All six hidden databases passed.'))
        if i==25:reason='Builds the run-start flag but counts all swipes instead of summing that flag.'
        if i==51:reason='The hinted version groups on ROW_NUMBER in the same SELECT and SQLite rejects it.'
        assert (tag=='sql')==('tests'in r)
        if 'tests'in r and i not in (25,51):assert all(x['ok']for x in r['tests'])
        data.append(classify(r,db[r['id']],tag,reason))
    assert len(data)==76
    result=summary(data)
    for f,body in [('runs',data),('results',result)]:
        (dest/(f+'.json')).write_bytes((json.dumps(body,ensure_ascii=False,indent=2)+'\n').encode())
    print(result['first'],result['fresh'])
    print({k:(v['core'],v['supported'],v['route'],v['passed'])for k,v in result['groups'].items()})
    print([(k,len(v))for k,v in result['complete_pairs'].items()])
    print(result['comparisons']['retry-method'])
if __name__=='__main__':output(Path(__file__).resolve().parent)
