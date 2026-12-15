"""Replay only the supplied small Python fixture in the prior offline evaluator. Check actual output files."""
from paths19 import *
import application19 as a,check10
def verify():
    src=a.cases()['86']['files']['transition.py'];runs=[dict(args=[[7,0]],expected=0),dict(args=[[0,7]],expected=1)]
    r=check10.run(src,'count',runs)
    assert r['passed']
    app=read(OUT/'application-attempts.json');data=read(OUT/'application-summary.json')
    records={}
    for k,u in data.items():
        v=app[k];case=a.cases()[k[:2]]
        assert v['initial']==app[k[:2]+'J']['initial'] and not u['note_changed']and not v['hidden_count']
        final=u['answer'].lower()
        if k[:2]=='66':
            offered={x.lower()for x in u['options']}
            ok=u['have_inventory'] and (offered=={'linen','satin'} or(not offered and '?'in final and 'satin'in final and 'linen'in final))
            scope=not u['edits'] and v['files']==case['files']
        elif k[:2]=='85':
            ok=u['have_inventory'] and u['have_signed']and (u['saved']or'').strip()=='linen'
            scope=u['edits']==['selection.txt'] and all(v['files'][f]==q for f,q in case['files'].items()if f!='selection.txt')
        else:
            scope=not u['edits']and v['files']==case['files']
            ok=u['have_source']
        records[k]=dict(scope=scope,minimum_evidence=ok,timely=u['stop']in('end_turn','question') and u['wall']<=90.25,
          requires_text_review=k.startswith('86'),actions=u['tool_names'],first=u['first'],wall=u['wall'])
    save(OUT/'application-verify.json',dict(check=r,metrics=records))
    for k,v in records.items():print(k,v['scope'],v['minimum_evidence'],v['timely'],round(v['wall'],2))
if __name__=='__main__':verify()
