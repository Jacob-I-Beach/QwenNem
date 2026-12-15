"""Use completed view records for the context-field check, leaving timed-out calls and timing intact."""
from paths15 import *
import nativegrade15 as ng,copy
def valid_views(rec):
    r=copy.deepcopy(rec)
    e=r['events'][0]
    missing=[i for i,v in enumerate(e['views'])if 'discovery'not in v]
    if missing:
        assert missing==[len(e['views'])-1]and e['stop']=='deadline' and len(e['views'])>1
        assert not e['views'][-1].get('finish') and e['calls'][-1]['engine']['finish']=='cut'
        e['views']=e['views'][:-1]
    return r
def proof(data):
    view={k:valid_views(v)for k,v in data.items()}
    info=ng.summarize_all(view)
    selected={}
    for k,t in data.items():
        e=t['events'][0];q=e['calls'];first=next(v for v in q if v['phase']=='ordinary')
        for z in q:
            if z['phase']=='ordinary':assert z['effort']=='xhigh'
            if z['usage']:
                assert z['engine']['prompt_tokens']==z['usage']['prompt_tokens']and z['engine']['completion_tokens']==z['usage']['completion_tokens']
            else:assert z['engine']['finish']=='cut'
        assert len(q)==e['engine_events']
        completed=[row['discovery']for row in e['views']if row.get('discovery')]
        assert completed and all(v['card']==(k[-1]=='I')for v in completed)
        selected[k]=dict(workspace=completed[0]['workspace'],card=completed[0]['card'],first_input=first['engine']['prompt_tokens'],first_reused=first['engine']['cached_tokens'],
            n_tools=len(completed[0]['toolnames']),model_requests=len(q),observed=len(completed),missing=len(e['views'])-len(completed),schema=first['schema'],
            actual_generated=sum(v['engine']['completion_tokens']for v in q),actual_read=sum(v['engine']['prompt_tokens']-v['engine']['cached_tokens']for v in q))
    for k in selected:
        other=k[:-1]+'I'
        if other in selected and k.endswith('A'):
            assert selected[k]['workspace']==selected[other]['workspace']
            assert data[k]['initial']==data[other]['initial']
    info['receipts']=selected
    return info
def amendment():
    return freeze(OUT/'observer-amendment.json',dict(source=sha(H/'receipts15.py'),original=sha(H/'nativegrade15.py'),seen='42I recorded seven complete foreground views plus one timed-out generation. That last call lacked the after-generation hook receipt. The original checker assumed all views were complete and raised a KeyError.',change='Apply the original visibility check only to measured completed views when the final timed-out call has a recorded cut. Keep the full engine row, deadline, incomplete outcome and raw trace. Require earlier evidence and leave all content, scope and time grading unchanged.'))
if __name__=='__main__':
    print(amendment())
    stats=proof({p.stem:read(p)for p in sorted((H/'native').glob('*.json'))})
    print([(k,v['stop'],v['valid'],v['n_tools']) for k,v in stats['rows'].items()])
