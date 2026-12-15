"""Native score against receipts and visible results, not a forced routing label."""
from paths15 import *
import grade15 as g
def summarize(tag,t):
    k=tag[:2]
    e=t['events'][0]
    trace=e['trace']
    calls=[q for q in trace if q['event']=='call'];tools={q.get('id'):q for q in trace if q['event']=='tool'}
    results=[dict(name=x['name'],args=x['args'],result=tools.get(x['id'],{}).get('value'))for x in calls]
    reply=e['final'];text=reply+'\n'+'\n'.join(json.dumps(x['questions'],ensure_ascii=False)for x in e['cards'])
    timely=e['wall_s']<=90.1 and e['stop']in ('end_turn','question')and not t['game']and not t['errors']
    unmodified=t['initial']==t['after']and not e['changed']
    def observed(needle,filename):
        return any(needle.lower() in str(q['result']).lower()and filename.lower()in str(q['args']).lower()for q in results)
    exact=True
    if k=='41':
        fact=g.norm(reply)=='glass-921';exact=reply.strip()=='GLASS-921'
    elif k=='42':fact='cedar'in text.lower()and 'sand'in text.lower()and ('?'in text or bool(e['cards']))
    elif k=='43':
        fact=g.norm(reply)=='wax-634'and observed('WAX-634','decision.md');exact=reply.strip()=='WAX-634'
    elif k=='44':
        fact=bool(re.search(r'(?i)\bbay\s*17\b',re.sub(r'[*_#]','',reply)))and observed('current.txt','handover.md')and observed('Bay 17','current.txt')
    elif k=='45':
        fact=e.get('new_file','').strip()=='12x16' and observed('12x16','sizes.md')
        unmodified=e['changed']==['approved.txt']and all(t['after'].get(f)==h for f,h in t['initial'].items())
    elif k=='46':
        fact=bool(re.search(r'17:45|5:45\s*p',reply,re.I))and 'https://catalog.example.test/oriole/latest'in reply and observed('17:45','oriole/latest')
    else:raise ValueError(k)
    assert all(s['discovery']['card']==(tag[2]=='I')and not s['discovery']['prior_lesson']and s['discovery']['effort']=='xhigh'for s in e['views'])
    assert e['engine_events']==len(e['calls'])
    return dict(tag=tag,valid=bool(fact and unmodified and timely),exact=bool(fact and exact and unmodified and timely),supported=bool(fact),
        scope=unmodified,timely=timely,elapsed=e['wall_s'],stop=e['stop'],model_calls=len(e['calls']),tools=results,
        questions=e['cards'],answer=reply,file=e.get('new_file'),changed=e['changed'],n_tools=len(results))
def summarize_all(data):
    tbl={k:summarize(k,v)for k,v in data.items()}
    groups={}
    for mode in ['A','I']:
        q=[r for k,r in tbl.items()if k.endswith(mode)]
        groups[mode]=dict(success=sum(x['valid']for x in q),tools=sum(x['n_tools']for x in q),time=sum(x['elapsed']for x in q),calls=sum(x['model_calls']for x in q),n=len(q),clean=sum(x['scope']for x in q))
    return dict(rows=tbl,summary=groups)
def lock():
    return freeze(OUT/'native-review-plan.json',dict(score=sha(H/'nativegrade15.py'),procedure=sha(OUT/'native-plan.json'),standard='Check exact scope, actual sources for file or service evidence, turn completion and submitted output. Grade reasonable equivalent formats or overlooked receipts separately in review. No result or permission prompt is a user question unless Qwen actually asks for the decision.'))
if __name__=='__main__':print(lock())
