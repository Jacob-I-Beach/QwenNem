"""Reconcile engine requests, reviewed trajectories and output files. No live scoring or execution."""
from base29 import *
from mask29 import safe
from score29 import aggregate
def check(lane):
    entry=read(H/f'operations/{lane}.json')
    cfg=entry['server']['config'];raw=entry['server'];arm=entry['arm']
    variant,combined=mapping(arm)
    assert cfg['engine']==read(R4/'r4-build.json')['digest']
    assert cfg['variant']==variant and cfg['separate_channels']==combined
    assert cfg['cache_ram']==4096 and cfg['ctx']==135168 and cfg['kv']=='q8' and cfg['slots']==963 and cfg['policy']['frozen']
    root=RUN/('factor'if arm=='D'else 'main')/lane
    log=(root/'stderr.log').read_text('utf8',errors='replace')
    if variant=='r4':
        assert str(PRE/'variants/r4/weights.q8')in log
        assert sha(PRE/'variants/r4/weights.q8')==read(R4/'exports/r4.json')['file']
    else:assert 'research tensor overlay:'not in log
    keys=entry['tickets']
    rows={t:read(F/(t+'.json'))for t in keys}
    assert all(z['ticket']==t and z['live']and not z['errors']and not z['game']for t,z in rows.items())
    output={};usage=[]
    masks={tr[nm]['mask']for tr in raw['records']for nm in ['before','prefilled','after']}
    assert len(masks)==1
    mask=masks.pop();assert int(mask,16).bit_count()==963
    for key,x in rows.items():
        summary=[];num=0
        for e in x['events']:
            assert e['engine_events']==len(e['calls'])and e['calls']
            ev=[]
            for c in e['calls']:
                assert c['phase']in ['auxiliary','ordinary','read-retry']
                usage.append(c['engine'])
                event={k:c.get(k)for k in ['phase','effort','sha256','normalized','schema','start_s','end_s','text_s','action','finish','engine']}
                event['ordinal']=len(usage)-1
                ev.append(event)
            plans=[z['policy']for z in e['views']if 'policy'in z]
            if not combined:assert all(p['effort']=='xhigh'and not p['guide']for p in plans)
            else:assert plans and plans[0]['guide']
            summary.append(dict(wall=e['wall_s'],first_text=e['channel']['first_answer'],initial=ev[0]['sha256'],calls=ev,choices=plans,
                         cards=len(e['cards']),file_changes=e['changed'],arrival=e['channel']['completed']))
        output[key]=dict(batch=lane,telemetry=summary,mid_triggered_by=x['mid'].get('trigger'),initial=x['initial'],after=x['after'],job=x['input_hash'])
    assert usage==raw['usage']and len(usage)==len(raw['records'])
    for c in usage:assert 0<=c['cached_tokens']<=c['prompt_tokens']
    signals=dict(requests=len(usage),completed_parser_reports=len(entry['channel']),
           open_draft=sum(a['draft_open']for a in entry['channel']),parse_changes=sum(not a['same']for a in entry['channel']),
           incomplete=sum(a['visible_open']>a['visible_close']for a in entry['channel']))
    return output,dict(config=cfg,signals=signals,ids=keys,ledger=raw['usage'],placement=digest(mask.encode()),started=entry['start'],ended=entry['ended'])
def collect(arms):
    observations={};batches={}
    for f in sorted((H/'operations').glob('*.json')):
        if read(f)['arm']not in arms:continue
        data,batch=check(f.stem)
        assert not(set(data)&set(observations))
        batches[f.stem]=batch;observations.update(data)
    jobs=read(OUT/'projects.json')
    assert len(set(z['placement']for z in batches.values()))==1
    assert set(observations)=={j+t for j in jobs for t in arms}
    votes={}
    for g in (['ABC','D']if 'D'in arms else ['ABC']):
        for k in jobs:
            ids=read(H/('keys'+g)/(k+'.json'))
            a=read(H/('masked'+g)/(k+'.json'));labels=read(H/('judgments'+g)/(k+'.json'))
            assert set(ids)==set(a)==set(labels)
            for mask,t in ids.items():
                obs=observations[k+t]
                obs.update(attempt=a[mask])
                assert obs['initial']=={p:digest(x.encode())for p,x in jobs[k]['files'].items()}
                votes[k+t]=labels[mask]
    save(OUT/'observations.json',observations);save(OUT/'batches.json',batches);save(OUT/'verdicts.json',votes)
    start={}
    for a,b in [('A','B')]+([('C','D')]if 'D'in arms else[]):
        def init(k,t):return observations[k+t]['telemetry'][0]['calls'][0]
        start[a+b]=dict(first_equal=sum(init(k,a)['sha256']==init(k,b)['sha256']for k in jobs),
             normalized_equal=sum(init(k,a)['normalized']==init(k,b)['normalized']for k in jobs),
             schema_equal=sum(init(k,a)['schema']==init(k,b)['schema']for k in jobs))
    save(OUT/'input-match.json',start)
    results=aggregate(OUT,arms)
    if arms=='ABC':pin(OUT/'primary.json',results)
    save(OUT/'results.json',results)
    print(arms,results['gate'],start)
    for k,v in results['totals'].items():print(k,v)
if __name__=='__main__':collect('ABCD'if '--fourth'in sys.argv else'ABC')
