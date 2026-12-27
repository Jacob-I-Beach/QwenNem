"""CPU-only row-coverage sensitivity, designed after inspecting the development omissions."""
from collections import Counter
from math import log
from statistics import median
import re
def words(s):
    return re.findall('[a-z0-9]+',s.lower())
def index(c,drop=False):
    docs=[Counter(words(r))for r in c['rows']]
    avg=sum(map(lambda d:sum(d.values()),docs))/len(docs)
    q=set(words(c['task']))
    if drop:
        q-=set('the what which so is does how in to and one a on as for per give first at if of are or an they use was after all only current their that from before with i my its when no this it you confirm could show must explain brief briefly reason by your why any have include'.split())
    def score(i):
        d=docs[i]
        length=.25+.75*sum(d.values())/avg
        s=0
        for term in sorted(q):
            freq=sum(term in x for x in docs)
            s+=log(1+(6.5-freq)/(.5+freq))*2.2*d[term]/(d[term]+1.2*length)
        return round(s,10)
    return [i+1 for i in sorted(range(6),key=lambda i:-score(i))]
def span(c,subset):
    return len('\n'.join(c['rows'][i-1]for i in sorted(subset)))
def compare(tasks):
    lib=[c for c in tasks if c['rows']]
    def result(select):
        ok=[];size=[];short=[]
        for c in lib:
            ix=select(c)
            sz=span(c,ix)
            size.append(sz);short.append(span(c,range(1,7))-sz)
            if set(c['need'])<=set(ix):ok.append(c['id'])
        return dict(coverage=len(ok),covered=ok,mean_chars=round(sum(size)/len(size),1),median_remaining=median(short),max_remaining=max(short))
    results={}
    for drop in [False,True]:
        for k in (3,4,5,6):
            results[('filtered'if drop else 'lexical')+str(k)]=result(lambda c:index(c,drop)[:k])
    for extra in [100,150,200,250,300,350]:
        def choose(c):
            rank=index(c)
            return rank if span(c,rank)-span(c,rank[:4])<=extra else rank[:4]
        results['append'+str(extra)]=result(choose)
    return results
