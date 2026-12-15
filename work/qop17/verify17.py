"""Portable checks. Standard library only. Do not start an engine or read anything outside the kit."""
from paths17 import *
import effects17 as e,compare17 as comp,warm17 as warm,mixed17 as mixed,labels17 as labels,cases17 as bank
def request(item):
    return dict(model='qwen4-local',temperature=0,seed=84751,max_tokens=item.get('limit',64),messages=item['messages'],stream=False,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
def public_values(rows):
    return [dict(id=r['id'],tokens=r['tokens'],suffix=r['suffix'],scores=e.rows(r))for r in rows]
def simple(row):
    return [(v['values'][0]-v['values'][1])for v in [row]]
def validate():
    if not __debug__:raise RuntimeError('Do not disable assertions')
    if (ROOT/'hashes.json').exists():
        files=read(ROOT/'hashes.json')
        for name,k in files.items():
            f=(ROOT/name).resolve();assert f.is_relative_to(ROOT.resolve())and sha(f)==k,name
        print('File digests',len(files))
    aplan=read(OUT/'activation-plan.json');splan=read(OUT/'stability-plan.json')
    for protocol in [aplan['source'],splan['scripts']]:
        for f,h in protocol.items():assert sha(H/f)==h,f
    for file,field,script in [('propagation-plan','source','propagate17'),('late-plan','code','late17'),('late-plan','builder','latebuild17'),('label-plan','source','labels17'),('mixed-plan','code','mixed17'),('warm-plan','driver','warm17'),('warm-plan','launcher','warmserver17')]:
        assert read(OUT/(file+'.json'))[field]==sha(H/(script+'.py')),script
    for tag in ['experiment','late']:
        meta=read(OUT/(tag+'-build.json'))
        assert meta['patch']==sha(OUT/(tag+'.patch'))
    assert sha(OUT/'directions.npz')==aplan['axes']
    assert read(OUT/'experiment-build.json')['digest']==splan['binary']==aplan['engine']
    assert read(OUT/'late-build.json')['digest']==read(OUT/'label-plan.json')['build']
    pilot=read(OUT/'positive-controls.json')
    for i,v in enumerate(pilot['patched']):
        vals=e.rows(v);orig=e.rows(pilot['control'][i]);twin=e.rows(pilot['control'][i^1])['base']
        assert orig['base']==orig['observe']==orig['restore']==vals['base']==vals['restore']
        assert vals['last']['hash']==twin['hash']and all(v==vals['base']for k,v in vals.items()if k.endswith('-self'))
    release,fixed=[read(OUT/('check-'+k+'.json'))for k in ('release','fixed1')]
    assert [(v['reply'],v['request'])for v in release['rows']]==[(v['reply'],v['request'])for v in fixed['rows']]
    movement=read(OUT/'effects.json');count=0;sham=0
    all_groups={}
    for group,fn in [('prior',bank.familiar),('new',bank.new),('lag',bank.token_position),('format',bank.prompt_follow)]:
        ds=read(OUT/(group+'-activation.json'));all_groups[group]=ds
        assert ds['items']==fn() and digest(enc(fn()))==aplan['dataset'][group]['hash']
        assert e.stats(group,ds)==movement[group]
        assert ds['capture']['runtime']==ds['edit']['runtime']==aplan['engine']
    fine=read(OUT/'fine.json');metric=read(OUT/'fine-results.json')
    assert fine['items']==bank.new()
    for i,v in enumerate(fine['interventions']):
        z=e.rows(v);u=e.rows(fine['baseline'][i]);prev=e.rows(all_groups['new']['interventions'][i])
        assert z['base']==z['restore']==z['sham35']==u['base']==u['observe']==u['restore']
        for key in set(z)&set(prev):assert z[key]==prev[key]
        for idx in range(30,40):assert z['twin'+str(idx)]==z['all'+str(idx)]
    for typ,r in metric.items():
        ff=[e.rows(q)for q,t in zip(fine['interventions'],fine['items'])if t['kind']==typ]
        for tag,x in r['table'].items():
            assert abs(statistics.mean(v['base']['margin']-v[tag]['margin']for v in ff)-x['movement'])<1e-8
        for i,q in r['increments'].items():
            assert abs(r['table']['all'+i]['movement']-r['table']['all'+str(int(i)-1)]['movement']-q['mean'])<1e-8
        assert r['preregistered_pattern']==(r['increments']['35']['mean']>max(0,*[r['increments'][str(i)]['mean']for i in (33,34,36)]))
    label=read(OUT/'label-data.json')
    assert labels.analyze(label)==read(OUT/'label-results.json')
    assert digest(enc(label['items']))==read(OUT/'label-plan.json')['data']
    lag=read(OUT/'propagation.json')
    for ds in [*all_groups.values(),fine,label,dict(interventions=lag['raw'])]:
        for row in ds['interventions']:
            states=e.rows(row);assert states['base']==states['restore']
            for name,r in states.items():
                if name in ('base','restore'):continue
                count+=1
                if name.startswith('sham'):
                    assert r==states['base'];sham+=1
    assert count==10544 and sham==600
    c1={v['id']:e.rows(v)for v in all_groups['new']['interventions']}
    c2={v['id']:e.rows(v)for v in all_groups['format']['interventions']}
    c3={v['id']:e.rows(v)for v in lag['raw']}
    assert len(c3)==12
    for tag,entry in lag['scores']['table'].items():
        for kind,z in [('before',c1),('through',c3),('after',c2)]:
            assert entry[kind]['mean_shift']==statistics.mean(z[k]['base']['margin']-z[k][tag]['margin']for k in c3)
        assert entry['marker_retained']==sum(c1[k][tag]['best']==332 for k in c3)
    readout=read(OUT/'readouts.json')
    for k,data in readout['observed'].items():
        for kind,m in readout['scores'][k].items():
            rows=[r for r in data if r['kind']==kind]
            assert len(rows)==m['n'] and m['single']==sum((v['coordinate']>0)==(v['side']==1)for v in rows)
            assert m['order']==sum(x['coordinate']<y['coordinate']for x,y in zip(rows[::2],rows[1::2]))
    print('Single-position interventions',count,'including',sham,'self-copies')
    assert comp.outcomes()==read(OUT/'stability-results.json')
    assert warm.analyze()==read(OUT/'warm-results.json')
    assert mixed.analyze()==read(OUT/'mixed-results.json')
    calls=0
    for name in splan['order']+warm.ORDER+mixed.ARMS:
        if len(name)==3:
            cases=splan['primers'][name[-1]]+splan['cases'];q=read(OUT/(name+'.json'))
        else:
            q=read(OUT/('mix-'+name+'.json'))
            cases=[dict(id='primer',messages=[dict(role='user',content='Reply with just the word Ready.')],limit=8)]+mixed.items(name)
            for t in q['rows']:
                if name[0]in 'nt':assert all(t[z]['mask']==warm.original('W'+name[0].upper()+'N')for z in ('before','ready','end'))
            if name[0]!='a':assert len({x[k]['slot_hash']for x in q['rows']for k in ('before','ready','end')})==1
        assert q['config']['engine']==aplan['engine']and q['config']['slots']==963
        for row,ledger,item in zip(q['rows'],q['ledger'],cases,strict=True):
            assert row['request']==digest(enc(request(item))) and row['id']==item['id'] and row['reply']==digest(row['text'].encode())
            assert (row['n'],0,row['out'])==(ledger['prompt_tokens'],ledger['cached_tokens'],ledger['completion_tokens'])
            for t in ('before','ready','end'):assert int(row[t]['mask'],16).bit_count()==963
            calls+=1
    assert calls==568
    import ui17
    assert ui17.render()==(OUT/'explorer.html').read_bytes()
    assert ui17.csv_contents()==(OUT/'comparison.csv').read_bytes()
    assert read(OUT/'dashboard-check.json')['sha256']==sha(OUT/'explorer.html')
    for role,n in [('N','numerical'),('T','narrative')]:
        assert warm.profile(warm.original('W'+role+'N'))==(OUT/(n+'-set.f32')).read_bytes()
    status=read(OUT/'verification-host.json')
    assert status['matched']and status['unseen_archive_digest_matched']
    assert status['checkpoint']['shards']==read(PRIOR/'checkpoint.json')['shards']
    assert read(OUT/'numerical-audit.json')['input_branches']==count
    print('Verified',calls,'server requests from 24 fresh processes, including primers.')
if __name__=='__main__':validate()
