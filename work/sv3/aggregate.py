from inspect_live import *
from verdicts import LABELS
from statistics import median
from collections import Counter
def compare(block,policies):
    sets={k:[r for r in block if r['policy']==k] for k in policies}
    assert all(len({r['job'] for r in v})==len(v)for v in sets.values())
    assert len(set(tuple(sorted(r['job'] for r in v))for v in sets.values()))==1
    table={}
    for k,v in sets.items():
        total=sum(r['wall_s'] for r in v)
        successes=sum(r['correct'] for r in v)
        actual=[r for r in v if r['job']!='07']
        deliveries=sum(r['correct'] for r in actual)
        table[k]=dict(prompts=len(v),correct=successes,strict_reliable=sum(r['reliable'] for r in v),
            finished=deliveries,answerable=len(actual),wall_s=round(total,2),median_s=round(median(r['wall_s']for r in v),2),
            correct_decisions_per_min=round(60*successes/total,3),finished_answers_per_min=round(60*deliveries/sum(r['wall_s']for r in actual),3),
            generated=sum(r['tokens'] for r in v),calls=sum(r['calls']for r in v),timeouts=sum(r['state']=='timeout' for r in v),
            tools=sum(len(r['actions'])for r in v),handoffs=sum(r['handed']for r in v),receipts=sum(bool(r['rendered']) for r in v),
            trigger_histogram=dict(Counter(str(r['trigger']) for r in v)))
    results={}
    for k1 in policies:
        for k2 in policies:
            if k1>=k2:continue
            one={r['job']:r for r in sets[k1]};two={r['job']:r for r in sets[k2]}
            a=[key for key,r in one.items() if r['correct'] and not two[key]['correct']]
            b=[key for key,r in two.items() if r['correct'] and not one[key]['correct']]
            results[k1+' versus '+k2]={k1+'_only':a,k2+'_only':b,'both':[key for key,r in one.items()if r['correct']and two[key]['correct']],'neither':[key for key,r in one.items()if not r['correct']and not two[key]['correct']]}
    return {'statistics':table,'differences':results}
def final():
    raw,rows,proof=gather()
    print('pending review',[r['id'] for r in rows if r['id'] not in LABELS])
    for a,r in zip(raw,rows):
        k=r['id'];tag,comment=LABELS.get(k,('unseen',''))
        ok=tag in ('pass','ask','caveat')
        if ok:
            assert r['source'] and (r['state']=='complete' or r['state']=='question' and r['job']=='07'),k
            if r['job'] in ('11','12'):assert r['artifact'],k
            if r['final_header'] is not None:assert r['final_header'],k
        if r['job']=='11' and r['artifact']:
            b=JOBS['11']['files']['gallery.ini'].replace('seconds=60','seconds=45').encode()
            assert a['after'][0]['gallery.ini']==digest(b)
        if r['job'] not in ('11','12'):assert not r['changed'],k
        if tag=='timeout':assert r['state']=='timeout'
        r.update(correct=ok,reliable=tag in ('pass','ask'),grade=tag,review=comment)
    if len(rows)<42 or any(r['grade']=='unseen'for r in rows):return
    main=compare([r for r in rows if r['policy']!='H'],'AFS')
    quantitative=compare([r for r in rows if int(r['job'])<=6],'AFSH')
    print(main['statistics']);print(quantitative['statistics'])
    print(quantitative['differences']['H versus S'])
    hashes={}
    for a in raw:
        for c in a['calls']:
            if c['phase']=='finish':hashes.setdefault(c['sha256'],[]).append({'id':a['id'],'finish':c['engine']['finish'],'tokens':c['engine']['completion_tokens'],'cached':c['engine']['cached_tokens']})
    save(OUT/'grades.json',safe(dict(primary=main,quantitative=quantitative,rows=rows,identical_final_requests={k:v for k,v in hashes.items() if len(v)>1})))
if __name__=='__main__':final()
