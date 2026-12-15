from base import *
import sys
import focus,held,scores
def compute(d):
    held.lock()
    assert len(d)==len(set(x['session']for x in d.values()))==len(held.ORDER)
    assert [x['id']for x in sorted(d.values(),key=lambda x:x['submitted'])]==held.ORDER
    tags=[]
    for tag,r in d.items():
        k,a=tag[:2],tag[2]
        scores.audit_row(r,held.JOBS[k],a)
        assert all(not item['records']for item in r['flags']['model_view'])
        rec=r['flags']['classification']
        if a=='F':
            if rec['label']!='unavailable':
                expected=digest(json.dumps(focus.payload(held.JOBS[k]['prompt']),ensure_ascii=False,separators=(',',':')).encode())
                assert r['calls'][0]['phase']=='request_reader' and expected==r['calls'][0]['sha256']
                assert rec['label'] in focus.HINT and rec['hint_present']==bool(focus.HINT[rec['label']])
            tags.append(dict(k=k,want=held.LABEL[k],chosen=rec['label'],match=held.LABEL[k]==rec['label'],seen=rec['hint_present'],s=rec.get('seconds',0)))
        else:assert rec['label']=='control'and not rec['hint_present']
    rows=[held.grade(x)for _,x in sorted(d.items())]
    sets={a:[v for v in rows if v['arm']==a]for a in 'AF'}
    tables={a:scores.summarize(xs,held.PAIRS)for a,xs in sets.items()}
    for a,t in tables.items():
        t['unnecessary_work']=sum(x['tool_count']for x in sets[a]if x['kind']in ('draft','unknown'))
        t['direct_targets']=sum(x['first']=='chat'for x in sets[a]if x['kind']in ('draft','unknown'))
        t['consumer_calls']=sum(1 for r in d.values() if r['id'].endswith(a) for c in r['calls']if c['phase']=='ordinary')
        t['mean_first_prompt_uncached']=sum(next(c['engine']['prompt_tokens']-c['engine']['cached_tokens']for c in r['calls'] if c['phase']=='ordinary') for r in d.values()if r['id'].endswith(a))/len(sets[a])
    summary=dict(table=tables,comparisons=scores.compare(sets['A'],sets['F'],held.PAIRS),reader=tags,correct=sum(t['match']for t in tags),local_read_s=round(sum(t['s']for t in tags),4),
     note='Same 90 s turn budget and normal tool options. The reader is a second call on the same model, billed to the trial as a whole. A new short request can evict cache context. Treat this as a full-system timing comparison. No credit for a label alone, no human vote.')
    return summary,rows
def saveall():
    d=scores.load_all('focus-receipts')
    summary,rows=compute(d)
    save(OUT/'focus-sessions.json',d)
    save(OUT/'focus-grades.json',rows)
    save(OUT/'focus-results.json',summary)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':saveall()
