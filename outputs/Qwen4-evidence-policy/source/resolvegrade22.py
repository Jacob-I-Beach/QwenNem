"""Human-readable, unblinded review of the independent resolution test."""
from base22 import *
F=OUT/'resolution'
def review(notes):
    data=read(F/'mechanical.json');assert set(notes)==set(data)
    rows={}
    for t,x in data.items():
        ok,note=notes[t];missing=x['target']=='CONTINUE'
        rows[t]=dict(**x,delivered=bool(ok),note=note,missing=missing)
    total=lambda group:dict(total=len(group),correct=sum(x['delivered']for x in group),seconds=sum(x['seconds'] for x in group))
    result=dict(rows=rows,review='Codex checked whether the evidence actually supports the requested response, the changed cases and missing facts. No preference labels.',gate=all(x['delivered']for i,x in rows.items()if not i.endswith('labels')),
       overall=total(list(rows.values())),by_condition={k:total([x for i,x in rows.items()if i.endswith('-'+k)])for k in ['source','changed','missing','bare','labels']})
    save(F/'review.json',result);print(result['overall'],result['by_condition'],result['gate'])
if __name__=='__main__':review(read(H/'resolve-notes.json'))
