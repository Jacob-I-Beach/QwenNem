"""Offline-only scoring repair. Joins the condition directory to the study path."""
from paired29 import *
def summarize():
    jobs=read(OUT/'projects.json');rules=read(OUT/'criteria.json')
    output={}
    for key in read(OUT/'followup-ids.json'):
        both={}
        for state in ['off','on']:
            raw=read(dest/state/(key+'C.json'))
            record=facts(key,raw,jobs,rules)
            path=[(i,j,x['policy']['sent'],x['policy'].get('restart',False))for i,t in enumerate(raw['events'])for j,x in enumerate(t['views'])if 'policy'in x]
            both[state]=dict(trajectory=record,first=raw['events'][0]['calls'][0]['sha256'],wall=sum(t['wall_s']for t in raw['events']),
                          calls=[dict(turn=i,step=j,sent=v,raised=q)for i,j,v,q in path],
                          ledger=[c['engine']for t in raw['events']for c in t['calls']])
        a,b=both['off'],both['on']
        cut=next((i for i,p in enumerate(b['calls'])if p['raised']),None)
        both['trigger']=cut
        both['first_equal']=a['first']==b['first']
        both['prior_equal']=a['calls'][:cut]==b['calls'][:cut]
        if cut is not None:
            calls=[read(dest/state/(key+'C.json'))['events']for state in ['off','on']]
            i,j=b['calls'][cut]['turn'],b['calls'][cut]['step']
            both['decision_input_equal']=all(i<len(c)and j<len(c[i]['views'])for c in calls)and len({c[i]['views'][j]['policy']['input']for c in calls})==1
        output[key]=both
        print(key,cut,both['first_equal'],both['prior_equal'],both.get('decision_input_equal'),[(round(v['wall'],1),[(a['stop'],a['answer'][:100],a['edits'])for a in v['trajectory']['turns']])for v in [a,b]])
    save(OUT/'paired.json',output)

if __name__=='__main__':summarize()
