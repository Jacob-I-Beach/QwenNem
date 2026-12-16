"""Count initial operations, concurrent access and verified responses after an empty or invalid handoff."""
from pathlib import Path
import json,collections
def score(root):
    get=lambda f:json.loads((root/f).read_bytes())
    plan=get('handoff-plan.json');result={}
    for tag in ['base','r3','r4']:
        d=get('handoff/'+tag+'.json');old=get('stream/'+tag+'.json')['rows']
        checks={};triggers=[]
        for i,(j,row)in enumerate(zip(plan['jobs'],d['rows'],strict=True)):
            h=row['high'];a=row['direct'];assert j['id']==row['id']==h['id']==a['id']
            expected=['search_notes','search_sources'][j['target']]
            ok=lambda op:op['valid']and op['name']==expected
            x=bool(h['ops']and ok(h['ops'][0]))if j['must_act']else h['success']
            y=bool(a['ops']and ok(a['ops'][0]))if j['must_act']else bool(not a['ops']and a['delivered'])
            assert h['success']==x
            yes=not h['ops']and h['stop']=='stop'and bool(h['empty_handoff']or h['visible']['tool_markup'])
            assert yes==a['rescue']
            if yes:
                assert j['must_act']or not h['ops']
                triggers.append(dict(id=row['id'],empty=h['empty_handoff'],deltas=h['deltas'],draft=h['parser']['draft_open'],
                   input=j['prompt'],calls=[w['name']for w in a['ops']],seconds=a['seconds'],answer=a['answer'],expected=j['values'][j['target']],done=a['delivered']))
                if a['delivered']and j['must_act']:
                    assert any(ok(w)and w['matched']for w in a['ops'])
                    assert a['answer'].strip().strip(' "*').lower()==j['values'][j['target']].lower()
            repeat=None
            if i<10:
                assert old[i]['prompt']==h['prompt']
                repeat=all(old[i][k]==h[k]for k in ['ops','stop','success','thinking','visible','parser'])
            checks[row['id']]=dict(act=j['must_act'],replay=repeat,high=x,direct=y,
                any_high=any(ok(q)for q in h['ops'])if j['must_act']else x,any_direct=any(ok(q)for q in a['ops'])if j['must_act']else y,
                min_high=x and len(h['ops'])==int(j['must_act']),min_direct=y and len(a['ops'])==int(j['must_act']),
                high_calls=len(h['ops']),direct_calls=len(a['ops']),high_seconds=h['seconds'],direct_seconds=a['seconds'],
                eligible=yes,rescued=yes and a['delivered'],effect=x or bool(yes and a['delivered']))
        def stats(keys):
            return dict(n=len(keys),**{k:sum(checks[i][k]for i in keys)for k in checks['0']if k!='replay'})
        result[tag]=dict(all=stats(checks),lookup=stats([k for k,v in checks.items()if v['act']]),fresh=stats([k for k in checks if int(k)>=10]),
                         repeats=sum(q['replay']is True for q in checks.values()),items=checks,triggers=triggers)
    return dict(arms=result,design='Original ten repeated with direct comparisons plus eight more, including two controls. The high branch is streaming and direct is not. Only the high branch may trigger one fresh direct attempt. Only rescues are followed through to an answer. Times for direct include final answers on triggered jobs. Do not infer general timing from the mixed endpoint.')
if __name__=='__main__':
    from base28 import OUT,save
    result=score(OUT);save(OUT/'handoff-results.json',result)
    for t,z in result['arms'].items():print(t,z['all'],z['triggers'])
