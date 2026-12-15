"""Post-hoc timing diagnostics, using receipts for arrival in the next model call. No estimate of savings."""
from paths20 import *
import collections,itertools,statistics
def measure(events):
    turns=[]
    for turn in events:
        results=[x for x in turn['trace']if x['event']=='tool']
        calls=[x for x in turn['trace']if x['event']=='call']
        views=turn['views']
        # Report the time of the next request only if action totals and preceding result counts agree.
        visible=[];count=0;clean=True
        for j,v in enumerate(views):
            acts=v.get('actions',[])
            if not acts:continue
            if j+1==len(views):break
            after=views[j+1];n=count+len(acts)
            if n>len(results)or n>len(calls) or v['previous_results']+len(acts)!=after['previous_results']:
                clean=False;break
            if sorted(x['name']for x in calls[count:n])!=sorted(acts):
                clean=False;break
            candidates={c['id']for c in calls[count:n]}
            seen=[x for x in results if x.get('id')in candidates]
            if len(seen)!=len(acts):
                clean=False;break
            for c in calls[count:n]:
                rr=[x for x in seen if x.get('id')==c['id']]
                if len(rr)!=1:clean=False;break
                value=rr[0]['value']
                visible.append(dict(tool=c['name'],arrival=after['at'],from_request=v['request'],next_request=after['request'],result_hash=digest(enc(value))))
            count=n
        turns.append(dict(ordered=clean,visible=visible if clean else[],wall=turn['wall_s']))
    return turns
def summary(src):
    allrows={k:measure(t['events'])for k,t in src.items()}
    sample=allrows['16X'][0]
    v=[t for t in sample['visible']if t['tool'].endswith('compute_check')]
    assert len(v)==2
    checks=[json.loads(r['value']['output'])for r in src['16X']['events'][0]['trace']if r['event']=='tool'and r['name'].endswith('compute_check')]
    assert all(q['status']=='ok'and '90.0%'in q['stdout']for q in checks)
    assert src['16X']['events'][0]['stop']=='deadline'
    return dict(cases=allrows,ordered=sum(t['ordered']for q in allrows.values()for t in q),turns=sum(len(a)for a in allrows.values()),
       observation=dict(case='16X',result=checks[0]['stdout'],arrival_s=v[0]['arrival'],second_arrival_s=v[1]['arrival'],
          until_stop_s=sample['wall']-v[0]['arrival'],resolution='The right filtered percentage was present together with an all-batches figure. One more file verification and another calculation occurred. No claim that all remaining time could be removed.'),
       scope='Observed Desktop foreground requests only. Tool outputs enter the next request at or before the timestamp shown. A repeated arrival timestamp can describe parallel actions. A recorded observation does not prove the student understood it. Terminal actions have no next request.')
if __name__=='__main__':
    rows={}
    for i in range(2):
        a=RESULTS/('agent-'+str(i)+'.json')
        if a.is_file():rows.update(read(a)['events'])
    if not rows:rows={x.stem:read(x)for x in (W/'applications/traces').glob('*.json')}
    v=summary(rows);print(v['observation'],v['ordered'],v['turns'])
    if len(rows)==48:save(RESULTS/'trajectory.json',v)
