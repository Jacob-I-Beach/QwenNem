"""Audit verified decisions per observation, price and source. Does not contact any provider."""
from tasks28 import *
from audition28 import root,models
def compile():
    jobs=cases()
    results=read(OUT/'teacher-results.json')
    counts={};by={};sets={}
    for tag,v in results['trials'].items():
        orig=read(OUT/'teacher-plan.json')['prices'][v['model']]
        tags={}
        for entry in v['rows']:
            k=entry['id'];j=jobs[k]
            src=read(root/v['model']/v['effort']/(k+'.json'))
            assert digest(enc(src))==entry['hash']
            assert all(src[z]==expected for z,expected in assess(j,src['actions'],src['text'],src['end']).items())
            for a in src['actions']:
                if a['valid']:
                    assert dispatch(j['item'],a['op'],{'query':a['query']}) in j['item']['records']
            tags[k]=entry
        assert set(tags)==set(jobs)
        sets[tag]={k for k,v in tags.items()if v['success']}
        full=[v for k,v in tags.items()if v['kind']=='competing'];needed=[v for k,v in tags.items()if v['kind']=='missing']
        def report(data):
            return dict(n=len(data),extra=sum(bool(z['ops'])for z in data),correct=sum(z['success']for z in data),clean=sum(z['clean']for z in data),
                unfinished=sum(z['end']=='unfinished'for z in data),length=sum(z['end']=='length'for z in data),
                exact_after_query=sum(z['success']and bool(z['ops'])for z in data),first_ok=sum(z['first_ok']for z in data))
        counts[tag]=dict(supplied=report(full),missing=report(needed),all=report(list(tags.values())))
        other=[set(k['id']for k in w['rows']if k['success'])for name,w in results['trials'].items()if name!=tag]
        counts[tag]['unique']=sorted(sets[tag]-set.union(*other))
    for m in models:
        a,b=[sets[m+'-'+x]for x in ['high','max']]
        by[m]=dict(max_only=sorted(b-a),high_only=sorted(a-b),both=len(a&b),neither=len(jobs)-len(a|b))
    coverage=set.union(*sets.values())
    z=dict(policies=counts,disagreements=by,covered=len(coverage),no_success=sorted(set(jobs)-coverage),
      note='High and maximum on different teacher calls with the same bank and cap. Each decision graded from observable tool evidence. Do not infer a model ranking across unrelated tasks. The synthetic bank permits at most two rounds and requires a subject-bearing query.')
    save(OUT/'teacher-audit.json',z)
    print(z)
if __name__=='__main__':compile()
