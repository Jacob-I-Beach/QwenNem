"""Summarize the separate adaptive comparison. Key and manual grading are offline."""
from base25 import *
import analyze25 as primary,analysis19
F=OUT/'adaptive'
def evaluate():
    p,b=map(read,[F/'protocol.json',F/'data.json'])
    assert not b['config']['policy']['frozen']and b['config']['arm']=='adaptive' and b['config']['cache_ram']==4096
    assert b['tags']==['99N']+p['order']
    marks=read(H/'adapt-notes.json')
    rows={};idx=0
    for t in b['tags']:
        k,arm=t[:2],t[-1]
        v=b['data'][t];e,=v['events'];cs=e['calls']
        start=idx;idx+=len(cs)
        if t=='99N':continue
        path=H/'adapt-records'/(t+'.json')
        label=marks[t];assert sha(path)==label['fingerprint']and analysis19.scrub(read(path))==v
        assert not v['notes'] and not v['hidden_count'] and not e['changed']
        key=p['criteria'][k];scope=label['turns'][0]
        expected=dict(target=key['wanted'],observations=key['proof'],links=[key['source']],retired=None)
        y=primary.turn(e,k,0,[e],expected)
        if scope:assert y['observed']and y['links']and y['timely']
        assert y['nudge']==0 and y['calls']<=int(arm=='S')and y['cue']<=int(arm=='C')
        active=next((i for i,u in enumerate(e['views'])if u['selection']['eligible']),None)
        match=None
        if active is not None:
            vtx=e['views'][active]
            match=dict(view=active,request=vtx['original'],packet=vtx['packet_hash'],history=y['controls'][0]['history'],
                       cache=y['controls'][0]['cached'],placement=b['records'][start+vtx['first_call']]['before']['hash'])
        rows[t]=dict(tag=t,k=k,arm=arm,grade=scope,supported=scope and not label['extra_claim'],unsupported=label['extra_claim'],
            note=label['note'],calls=y['calls'],drafts=y['drafts'],cue=y['cue'],wall=y['wall'],stop=e['stop'],final=y['reply'],
            ops=y['ops'],first=cs[0]['sha256'],trigger=match,mask=b['records'][start]['before']['hash'],
            observation=[a['url'] for a in primary.earlier.evidence([e])],advice=y['probe'])
    assert len(rows)==32 and idx==len(b['usage'])==len(b['records'])
    summary={};pairs={};arms='NXCS'
    for a in arms:
        subset=[v for v in rows.values()if v['arm']==a]
        summary[a]=dict({f:sum(z[f]for z in subset)for f in ['grade','supported','calls','drafts','cue','wall','unsupported']},
           stops=dict(collections.Counter(z['stop']for z in subset)),miss=[z['k']for z in subset if not z['grade']],
           tools=sum(len(z['ops'])for z in subset))
    for k in p['jobs']:
        m=[rows[k+a]for a in arms];first,second,c,s=m
        assert len({v['first'] for v in m})==1
        u,w=c['trigger'],s['trigger']
        comparable=u and w
        pairs[k]=dict(ordinary_repeats_text=first['final']==second['final'],ordinary_repeats_grade=first['grade']==second['grade'],
            distinct_start_masks=len({v['mask']for v in m}),CS_common_at_signal=all(u[z]==w[z]for z in ('history','packet','cache'))if comparable else None,
            CS_same_body=u['request']==w['request']if comparable else None,
            CS_same_placement=u['placement']==w['placement']if comparable else None)
    save(F/'results.json',dict(rows=rows,totals=summary,pairs=pairs))
    print(summary,pairs)
if __name__=='__main__':evaluate()
