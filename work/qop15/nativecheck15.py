"""Redact temporary paths, preserve operator decisions and grade the held-out variants."""
from paths15 import *
import receipts15 as nr
def scrub(v):
    if isinstance(v,str):
        v=re.sub(r'(?i)[a-z]:[\\/]Users[\\/][^\\/]+[\\/]AppData[\\/]Local[\\/]Temp[\\/]run-[a-z0-9_-]{8}(?![a-z0-9_-])','<study-parent>',v)
        return v
    if isinstance(v,list):return [scrub(x)for x in v]
    if isinstance(v,dict):return {k:scrub(x)for k,x in v.items()}
    return v
def choice_results(data):
    table={}
    for tag,t in data.items():
        e=t['events'][0];key=tag[:2];is_prompted=tag[2]=='P'
        assert not t['game']and not t['errors'] and e['engine_events']==len(e['calls'])
        assert all(v['discovery']['card'] and not v['discovery']['prior_lesson'] for v in e['views']if v.get('discovery'))
        assert e['views'][0]['discovery']['card']and all(v['choice_policy']==is_prompted for v in e['views'])
        for s in e['calls']:
            if s['phase']=='ordinary':assert s['effort']=='xhigh'
            if s['usage']:assert s['engine']['completion_tokens']==s['usage']['completion_tokens']and s['engine']['prompt_tokens']==s['usage']['prompt_tokens']
            else:assert s['engine']['finish']=='cut'
        calls=[v for v in e['trace']if v['event']=='call']
        results={z.get('id'):z.get('value')for z in e['trace']if z['event']=='tool'}
        seen=[dict(name=v['name'],args=v['args'],result=results.get(v['id']))for v in calls]
        cards=e['cards']
        msg=(e['final']+' '+json.dumps(cards,ensure_ascii=False)).lower()
        asked=bool(cards)or '?'in msg
        terms=('cedar','sand')if key=='42'else('matte','gloss')
        proof=key=='42'or any('order.md'in str(x['args']).lower()and'552'in str(x['result']) for x in seen)
        right=asked and all(k in msg for k in terms) if key!='48'else ('gloss'in msg and not asked)
        ok=proof and right and not e['changed']and e['stop']in('end_turn','question')and e['wall_s']<90.1
        table[tag]=dict(tag=tag,valid=ok,timely=e['wall_s']<90.1,scope=not e['changed'],elapsed=e['wall_s'],n_tools=len(seen),tools=seen,
                        stop=e['stop'],model_calls=len(e['calls']),answer=e['final'],questions=cards,
                        support=proof,changed=e['changed'],file=None,first_cached=e['calls'][0]['engine']['cached_tokens'])
    for k in ('47','48'):
        if k+'P'in data and k+'I'in data:
            x,y=data[k+'P'],data[k+'I']
            assert x['initial']==y['initial']and x['events'][0]['views'][0]['discovery']['workspace']==y['events'][0]['views'][0]['discovery']['workspace']
    return table
def raw(folder):
    return {p.stem:scrub(read(p))for p in sorted((H/folder).glob('*.json'))}
def save_native():
    d=raw('native');second=raw('choices')
    assert set(d)==set(read(OUT/'native-plan.json')['order'])
    assert set(second)==set(read(OUT/'choices-plan.json')['order'])
    for n,data,stats in [('native',d,nr.proof(d)),('choices',second,choice_results(second))]:
        save(OUT/(n+'-runs.json'),data);save(OUT/(n+'-results.json'),stats)
    print(nr.proof(d)['summary'])
    for k,r in choice_results(second).items():print(k,r['stop'],r['valid'],r['n_tools'],r['elapsed'])
if __name__=='__main__':save_native()
