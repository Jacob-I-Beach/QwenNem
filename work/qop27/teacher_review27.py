"""Check every accepted teacher action locally. Publish only aggregate labels, never a raw API conversation."""
from course27 import *
from mix27 import examples,sources,root,providers
def check():
    q=read(OUT/'auditions.json');cards=records();run=read(H/'training.json')
    rows,meta,dev,chosen=examples()
    assert run==dict(rows=rows,dev=dev)
    stats={}
    for model in sources:
        seen={};cases=[];retained=[]
        for f in sorted((root/model).glob('*.json')):
            x=read(f);item=cards[x['id']]
            if x['accepted']:
                assert candidate(item,x['source'],x['query'],x['reply'])
                cases.append(x['id'])
            if chosen[x['id']]['author']==model:
                assert x['accepted']and chosen[x['id']]['query']==x['query'].strip()
                retained.append(x['id'])
        assert cases==q['stages'][model+'-strict']['ids']
        stage=dict(strict=len(cases),selected=len(retained),selected_tasks=retained)
        if model in providers:
            ds=[read(x)for x in sorted((root/'parallel'/model/'tools').glob('*.json'))]
            strict=set(cases);compared={v['id']for v in ds}
            relaxed={x['id']for x in ds if x['accepted']}
            for x in ds:
                if x['accepted']:
                    task=cards[x['id']]
                    assert options(x['reply'])==options(task['values'][x['target']])
                    assert any(w['valid']and w['name']==NAMES[x['target']]and call(task,w['name'],dict(query=w['query']))==task['records'][x['target']]for w in x['queries'])
            stage.update(same_subset_strict=len(strict&compared),relaxed=len(relaxed),
                 strict_only=len((strict&compared)-relaxed),relaxed_only=len(relaxed-strict),
                 both=len(strict&relaxed),extra_wrong_scope=sum(any(w['name']!=NAMES[v['target']]for w in v['queries'])for v in ds))
        stats[model]=stage
    assert sum(v['selected']for v in stats.values())==51
    save(OUT/'teacher-review.json',dict(teachers=stats,
        scope='Teacher models supplied checked query text in 51 of 64 starting demonstrations. The remaining 13 use a verified authored lookup. The larger dialogue curriculum reuses those decisions. Do not count the switched and history variants as new teacher discoveries. The first and parallel attempts differ in output cap and sampling.'))
    print(stats)
if __name__=='__main__':check()
