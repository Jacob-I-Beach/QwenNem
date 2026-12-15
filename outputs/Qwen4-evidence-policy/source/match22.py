"""Locate the first experimental signal and whether the visible trajectories agree before it."""
from base22 import *
def thin(x):
    if x.get('event')=='answer':return ('answer',x['text'])
    if x['event']=='call':return ('call',x['name'],x['args'])
    if x['event']=='tool':return ('tool',x.get('name'),x.get('value'))
    return None
def decoded(x):
    if x.get('event')!='tool':return {}
    try:r=json.loads(x['value']['output'])
    except (TypeError,KeyError,ValueError):return {}
    return r if isinstance(r,dict)else{}
def point(left,right):
    l,r=[v['events'][0]for v in (left,right)]
    a,b=[ [t for t in e['trace']if t['event']in ('answer','call','tool')]for e in [l,r]]
    def altered(y):
        data=decoded(y)
        if 'context_record'in data:return 'linked context'
        if 'research_progress'in data:return 'no progress'
        if y['event']=='tool'and 'requested result appears to be a report'in str(y['value']):return 'held write'
        return ''
    at=next((i for i,w in enumerate(b)if altered(w)),None)
    if at is None and any(v.get('held')for v in right.get('journal',[])):
        at=next((i for i,w in enumerate(b)if w['event']=='tool' and w.get('name') in ('write_file','edit','replace')),None)
    before=min(len(a),len(b))
    strict=next((i for i,(x,y)in enumerate(zip(a,b))if thin(x)!=thin(y)),before)
    def normalize(t):
        if t['event']!='tool':return thin(t)
        d=decoded(t)
        if not d:return thin(t)
        for k in ['next','research_progress','context_record']:d.pop(k,None)
        return ('tool',t.get('name'),d)
    def pairs(seq):
        return [normalize(w)for w in seq if w['event']!='answer']
    same_observed=None;prior_equal=None;through=None
    if at is not None:
        before_items=pairs(b[:at]);other=pairs(a)
        prior_equal=other[:len(before_items)]==before_items
        with_obs=pairs(b[:at+1])
        same_observed=other[:len(with_obs)]==with_obs
        through=strict>=at
    return dict(first_body=l['calls'][0]['sha256']==r['calls'][0]['sha256'],first_cached=l['calls'][0]['engine']['cached_tokens']==r['calls'][0]['engine']['cached_tokens'],
     signal=(altered(b[at]) or'held write')if at is not None else None,signal_item=at,matching_events=strict,same_prefix=through,
     same_tool_prefix=prior_equal,same_including_source_without_hint=same_observed,same_end=l['final']==r['final']and l['stop']==r['stop']and l['changed']==r['changed'],
     left_first=l['views'][0].get('actions',[]),right_first=r['views'][0].get('actions',[]))
def main():
    original={k:v for i in range(6)for k,v in read(OUT/f'worker-{i}.json')['data'].items()}
    diag=read(OUT/'diagnosis/replays.json')['data']
    def both(data):
        return {k:point(data[k+'S'],data[k+'E'])for k in sorted({t[:2] for t in data if t.endswith('E')})}
    out=dict(primary=both(original),diagnostic=both(diag),unit='Trace items, zero based. Ignores ephemeral tool-call IDs. The strict prefix also requires identical visible progress messages. The normalized tool comparison ignores the added guidance and structure. The first blocking denial necessarily differs from an applied write. No signal means no claim that the tested mechanism caused the outcome.')
    save(OUT/'prefixes.json',out)
    print([(n,[(t,v['signal'],v['same_prefix'],v['same_tool_prefix'])for t,v in out[n].items()])for n in ['primary','diagnostic']])
if __name__=='__main__':main()
