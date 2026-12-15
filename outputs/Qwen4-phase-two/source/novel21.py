"""Retrospective observation only. Detect consecutive all-search rounds with no new lead, never cut an answer."""
from paths21 import *
def update(state,items):
    """A mixed step, an unseen source, a possible new lead or an unrecognized result clears the streak."""
    confirmed=state['opened']
    for name,content in items:
        if name=='read_source' and content.get('status')=='passages'and content.get('passages')and content.get('url'):
            confirmed.add(content['url'])
    reason=None
    if items and all(n=='search_sources' for n,t in items):
        if all(c.get('status')=='no_results' and not c.get('results')for n,c in items):reason='empty'
        elif all(c.get('status')=='found'and c.get('results') and all(isinstance(q,dict)and q.get('url')in confirmed for q in c['results'])for n,c in items):
            reason='repeated open link'
    state['streak']=state['streak']+1 if reason and reason==state.get('reason')else int(bool(reason))
    state['reason']=reason
    return reason if state['streak']==2 else None
def fresh():return dict(opened=set(),streak=0,reason=None)
def test():
    a=('search_sources',dict(status='no_results',results=[]))
    b=('search_sources',dict(status='found',results=[dict(url='p')]))
    c=('read_source',dict(status='passages',passages=['claim'],url='p'))
    n=('read_file',{})
    d=('search_sources',dict(status='found',results=[dict(url='p'),dict(url='q')]))
    def alarms(groups):
        s=fresh()
        return [i for i,g in enumerate(groups)if update(s,g)]
    assert alarms([[a,a,a],[b],[c]])==[]
    assert alarms([[a],[a],[a]])==[1]
    assert alarms([[a],[a,n]])==[]
    assert alarms([[b],[b],[b]])==[]
    assert alarms([[c],[b],[b]])==[2]
    assert alarms([[c],[b],[d],[b]])==[]
    assert alarms([[a],[a,b]])==[]
    assert alarms([[a],[c],[a]])==[]
    return 8
def describe(e):
    state=fresh();trace=e['trace'];calls=[x for x in trace if x['event']=='call']
    returns={x['id']:x['value']for x in trace if x['event']=='tool'}
    j=0;alerts=[];tally=0;reads=[];steps=0
    for i,v in enumerate(e['views']):
        labels=v.get('actions',[])
        batch=calls[j:j+len(labels)];j+=len(labels)
        assert sorted(labels)==sorted(x['name']for x in batch)
        observations=[]
        for x in batch:
            result=returns.get(x['id'],{})
            name=x['name'].split('__')[-1]
            if name=='search_sources':tally+=1
            try:obj=json.loads(result.get('output',''))
            except (ValueError,TypeError,AttributeError):obj={}
            if not isinstance(obj,dict):obj={}
            observations.append((name,obj))
            if name=='read_source' and obj.get('status')=='passages':reads.append(i)
        if any(name=='search_sources'for name,o in observations):steps+=1
        event=update(state,observations)
        if event and i+1<len(e['views']):
            alerts.append(dict(signal=event,round=i+1,searches_so_far=tally,first_opportunity_s=e['views'][i+1]['at']))
    assert j==len(calls)
    for t in alerts:
        t['later_page_read']=any(t['round']<=d for d in reads)
        t['later_searches']=tally-t['searches_so_far']
    return dict(alerts=alerts,searches=tally,search_rounds=steps,opened_pages=len(state['opened']),stop=e['stop'])
def compute():
    b=read(OUT/'progress/data.json')
    receipts={tag:b['data'][tag]for tag in b['tags'][2:]}
    for i in range(6):
        for tag,v in read(OUT/('block-'+str(i)+'.json'))['data'].items():
            if tag[:2]in ('11','12'):receipts[tag]=v
    rows={tag:describe(r['events'][0])for tag,r in receipts.items()}
    assert len(rows)==18
    evidence=dict(controls=test(),traces=len(rows),cases=rows,
       signal='Inspect after two consecutive complete all-search rounds showing either only no-match results, or only links that previously returned readable passages. A new link, mixed activity or unknown status clears the count.',
       limits='Post hoc analysis of exposed, finite, snapshot cases. A link can carry updates or several relevant passages. This detects repetition, not sufficiency. Never force a stop solely from this signal. No counterfactual output, corrected task or time savings were observed. Compare an evidence check to a cost-matched alternative in future tests.')
    save(OUT/'search-monitor.json',evidence)
    print('Flagged',[(t,v['alerts'][0])for t,v in rows.items()if v['alerts']])
if __name__=='__main__':compute()
