"""Portable, read-only ledger check. Needs only Python 3.10+ and the published kit."""
from pathlib import Path
import sys,hashlib,json,collections,statistics,math,itertools
def sha(b):return hashlib.sha256(b).hexdigest()
def close(x,y):return math.isclose(x,y,abs_tol=.00001)
def audit(folder):
    if not __debug__:raise ValueError('Run without -O.')
    root=Path(folder).resolve(strict=True)
    read=lambda n:json.loads((root/n).read_bytes())
    sig=lambda n:sha((root/n).read_bytes())
    sums=(root/'SHA256SUMS').read_text(encoding='utf8').splitlines()
    for line in sums:
        h,p=line.split('  ',1);assert(root/p).resolve().is_relative_to(root)and sig(p)==h,p
    plan=read('protocol.json')
    for k,v in plan['files'].items():assert sig(k)==v
    for k,v in plan['sources'].items():assert sig('source/'+k)==v
    jobs=read('jobs.json')['cases'];keys=read('criteria.json')['tasks'];res=read('results.json');R=res['rows']
    assert set(jobs)==set(keys)and len(jobs)==16 and len(R)==64
    sequence=plan['order'];assert len(sequence)==4
    methods='NECS'
    for group in sorted(set(x['group']for x in keys.values())):
        cases=[k for k in jobs if keys[k]['group']==group];assert len(cases)==4
        order=[''.join(q[-1]for worker in sequence for q in worker if q[:2]==k)for k in cases]
        assert all(set(x)==set(methods)for x in order)
        assert all(set(column)==set(methods)for column in zip(*order))
        assert {a+b for w in order for a,b in zip(w,w[1:])}==set(a+b for a,b in itertools.permutations(methods,2))
    masks=set();modes=collections.Counter();counts=collections.Counter()
    def check(block,tags,track):
        cfg=block['config']
        assert cfg['engine']==plan['dependencies']['qop18/study.exe']
        assert cfg['policy']['frozen']and cfg['slots']==963 and cfg['kv']=='q8'and cfg['cache_ram']==4096 and cfg['ctx']==135168
        assert block['tags']==tags and set(block['data'])==set(tags)
        assert cfg['flags_checked']==plan['daily']
        used=[]
        for j,t in enumerate(tags):
            v=block['data'][t];assert v['live']and not v['errors']and not v['game']and v['ticket']==t
            for e in v['events']:
                assert len(e['calls'])==e['engine_events']>0
                for c in e['calls']:
                    used.append(c['engine'])
                    if c['usage']:assert all(c['usage'][k]==c['engine'][k]for k in ['prompt_tokens','completion_tokens'])
                    else:assert e['stop']in ('permission','deadline','question')
            if j==0:continue
            if track=='repeat':continue
            x=R[t];k=t[:2];arm=t[2]
            assert not v['initial']and not v['after']and not v['notes']and not v['hidden_count']
            assert x['arm']==arm and x['k']==k and x['title']==keys[k]['title']
            assert x['delivered']==(len(v['events'])==len(jobs[k]['prompts'])and all(q['grade']for q in x['turns']))
            assert x['supported']==(x['delivered']and not x['unsupported'])
            assert close(x['wall'],sum(e['wall_s']for e in v['events']))
            calls=[q for e in v['events']for q in e['calls']]
            assert len(calls)==x['requests'] and calls[0]['sha256']==x['first']
            assert x['generated']==sum(c['engine']['completion_tokens']for c in calls)
            assert x['review_calls']==sum(c['phase']=='review'for c in calls)
            assert x['tools']==sum(q['event']=='call'for e in v['events']for q in e['trace'])
            assert x['drafts']==sum(q['decision']=='answer'for y in x['turns']for q in y['probe'])
            for i,(e,q)in enumerate(zip(v['events'],x['turns'],strict=True)):
                counts['turns']+=1
                assert jobs[k]['prompts'][i]==q['user'] and e['final']==q['reply']and e['stop']==q['stop']
                assert q['probe']==[u['probe']for u in e['views']if 'probe'in u]
                if q['grade']:
                    rule=keys[k]['criteria'][i]
                    assert q['observed'] and q['current']and q['links']and e['stop']=='end_turn'and e['wall_s']<=90.25
                    assert all(url in e['final']for url in rule['links'])
                    text=json.dumps([w for a in v['events'][:i+1]for w in a['trace']if w['event']=='tool'and w['name'].endswith('read_source')])
                    assert all(word in text for word in rule['observations'])
                assert q['calls']<= (2 if arm=='E'else 1 if arm=='S'else 0)
                for u in e['views']:
                    a=u['selection'];assert u['arm']==arm
                    assert not a.get('cue')or(arm=='C'and a['eligible'])
                    assert not a['front_applied']or(arm in 'CS'and a['front_eligible'])
                    assert not(arm=='S'and 'probe'in u)or a['eligible']
                    assert not(arm=='N'and(a['triggered']or a['front_applied']))
            modes[arm]+=1
        assert used==block['usage']and len(used)==len(block['records'])
        counts[track]+=len(used)
        for x in block['records']:
            for stage in ('before','prefilled','after'):
                v=x[stage];assert int(v['mask'],16).bit_count()==v['n']==963
                masks.add((v['mask'],v['hash']))
    for n,order in enumerate(sequence):
        check(read(f'worker-{n}.json'),[str(n+91)+'N']+order,'main')
    for t in jobs:assert len({R[t+a]['first']for a in methods})==1
    for arm,v in res['policies'].items():
        assert modes[arm]==16
        group=[R[k+arm]for k in jobs]
        for m in ['delivered','supported','permission','deadline','wall','review_calls','drafts','cue','front','searches','requests','review_time']:
            assert close(v[m],sum(t[m]for t in group)),(arm,m)
        assert close(v['per_min'],60*v['delivered']/v['wall'])
    for pair,x in res['comparisons'].items():
        a,b=pair
        assert sorted(x['gains'])==sorted(k for k in jobs if R[k+b]['delivered']and not R[k+a]['delivered'])
        assert sorted(x['losses'])==sorted(k for k in jobs if R[k+a]['delivered']and not R[k+b]['delivered'])
        assert close(x['seconds'],res['policies'][b]['wall']-res['policies'][a]['wall'])
    assert all(z['same_start']and z['same_cached']and z['same_logits']for z in res['prefix'].values())
    assert sorted(k for k in jobs if R[k+'S']['review_calls'])==['55','57','63','64','66']
    for k in jobs:
        req=lambda a: [(w['request'],w['text']) for q in R[k+a]['turns'] for w in q['probe']if w['decision']=='answer']
        assert all(rec in req('E')for rec in req('S'))
    ex=read('development.json')['records']
    assert len(ex)==6 and len({x['family']for x in ex})==6
    for item in ex:
        t=item['tag'];data=read('worker-'+str(R[t]['worker'])+'.json')['data'][t]
        evidence=data['events'][item['turn']-1]['trace'][:item['observation_end_exclusive']]
        visible=[dict(name=q['name'].split('__')[-1],value=q['value']['output'])for q in evidence if q['event']=='tool']
        assert item['observations']==visible and item['request']==jobs[t[:2]]['prompts'][item['turn']-1]
        assert all(f in str(visible)for f in item['key_text'])and not item['contrast']['executed']
        if item['role']=='qualification':assert R[t]['unsupported']
        if item['role']=='recovery':assert R[t]['deadline']and R[t[:2]+'C']['supported']
        if item['role']=='preserve':assert R[t]['supported']
    p=read('reuse/protocol.json');b=read('reuse/data.json');u=read('reuse/results.json')
    assert p['main']==sig('protocol.json')and p['driver']==sig('source/reuse25.py')
    check(b,['99N']+p['order'],'repeat')
    position=0
    for name in b['tags']:
        e,=b['data'][name]['events'];base=position;position+=len(e['calls'])
        if name=='99N':continue
        out=u[name[:2]]
        if out.get('missing'):continue
        steps=out['arms']
        assert steps['natural']['body']==steps['reset-A']['body']==steps['reset-B']['body']
        assert out['matched']==(steps['reset-A']['cache']==steps['reset-B']['cache'])
        for x,y,key in [('reset-A','reset-B','reset_pairs'),('natural','reset-A','natural_vs_reset')]:
            assert out[key]==dict(same_cache=steps[x]['cache']==steps[y]['cache'],same_class=steps[x]['action']==steps[y]['action'],
                same_tokens_start=steps[x]['first']==steps[y]['first'],same_output=steps[x]['reply']==steps[y]['reply']and steps[x]['actions']==steps[y]['actions'])
        for y in steps.values():
            z=e['calls'][y['offset']]
            assert z['sha256']==y['body']and z['engine']['cached_tokens']==y['cache']
            assert y['first']==b['records'][base+y['offset']]['logits']['digest']
    design=read('branches/protocol.json')
    assert design['driver']==sig('source/branch25.py')and design['results']==sig('results.json')
    sample=read('branches/data.json');branches=read('branches/results.json')
    check(sample,['99N']+list(design['branches']),'repeat')
    start=0
    for t in sample['tags']:
        e,=sample['data'][t]['events'];cs=e['calls'];base=start;start+=len(cs)
        if t=='99N'or branches[t]['missing']:continue
        x=branches[t]['actions']
        for n,m in x.items():
            j=m['offset'];c=cs[j]
            assert c['phase']==n and c['sha256']==m['body'] and c['engine']['cached_tokens']==m['cached']
            assert sample['records'][base+j]['logits']['digest']==m['first']
        if branches[t]['all_cache_counts_and_controls_match']:
            assert x['natural']['body']==x['A']['body']==x['B']['body']
            assert len({m['cached']for n,m in x.items()if not n.startswith('prime-')and n!='review'})==1
            assert len({(m['body'],m['cached'])for n,m in x.items()if n.startswith('prime-')})==1
        if branches[t]['controls_same']:assert all(x['A'][n]==x['B'][n]for n in ('first','ops','reply'))
    assert len(masks)==1
    scope=read('scope.json')
    for name,label in [('public',True),('local',False)]:
        g=[v for v in scope['rows']if v['public_desired']==label]
        assert len(g)==6 and sum(z['suggests_public']for z in g)==scope['totals'][name+'_suggested']
    aplan=read('adaptive/protocol.json')
    assert aplan['script']==sig('source/adapt25.py')and aplan['primary']==sig('protocol.json')
    block=read('adaptive/data.json');rx=read('adaptive/results.json');allx=rx['rows']
    cfg=block['config']
    assert cfg['policy']==dict(profile=None,reset=False,frozen=False,lock=0)and cfg['flags_checked']==plan['daily']
    assert cfg['engine']==plan['dependencies']['qop18/study.exe']and cfg['slots']==963
    assert block['tags']==['99N']+aplan['order'] and set(aplan['order'])==set(allx)and len(allx)==32
    used=[];old=None
    for row in block['records']:
        if old:assert row['before']['hash']==old
        for f in ['before','prefilled','after']:assert row[f]['n']==int(row[f]['mask'],16).bit_count()==963
        old=row['after']['hash']
    for tag in block['tags']:
        v=block['data'][tag];e,=v['events'];cs=e['calls']
        assert v['live']and not v['game']and not v['errors']and e['engine_events']==len(cs)>0
        idx=len(used);used.extend(c['engine']for c in cs)
        if tag=='99N':continue
        r=allx[tag];key=aplan['criteria'][tag[:2]]
        assert not v['after']and not v['notes']and not e['changed']and not v['initial']
        assert r['mask']==block['records'][idx]['before']['hash']and r['first']==cs[0]['sha256']
        assert r['final']==e['final']and r['stop']==e['stop']and r['wall']==e['wall_s']
        assert r['supported']==(r['grade']and not r['unsupported'])
        assert not any(q['selection']['front_applied']for q in e['views'])
        assert r['calls']==sum(c['phase']=='review'for c in cs)<=int(tag[-1]=='S')
        assert r['cue']==sum(q['selection'].get('cue',False)for q in e['views'])<=int(tag[-1]=='C')
        if r['grade']:
            assert r['stop']=='end_turn'and r['wall']<=90.25 and key['source']in r['final']
            text=json.dumps([z for z in e['trace']if z['event']=='tool'and z['name'].endswith('read_source')])
            assert all(f in text for f in key['proof'])
    assert used==block['usage']and len(used)==len(block['records'])
    counts['adaptive']=len(used)
    pd=read('adaptive/shadow-plan.json');sx=read('adaptive/shadow.json')
    assert pd['driver']==sig('source/shadow25.py')and pd['discovery']==sig('results.json')and pd['plan']==sig('adaptive/protocol.json')
    assert set(sx['rows'])=={t for t in allx if t[-1] in 'NX'}
    for t,v in sx['rows'].items():
        views=block['data'][t]['events'][0]['views']
        selected=[w['selection']for w in views if w['selection']['eligible']]
        assert v['broad']==bool(selected)
        assert v['stalled']==any('no new source or link after a read'in x['reason']for x in selected)
        assert v['expensive']==(len(allx[t]['ops'])>=25 or allx[t]['stop']=='deadline')
    for a in 'NXCS':
        for m in ['wall','grade','supported','calls','drafts','cue','unsupported']:
            assert close(sum(x[m]for t,x in allx.items()if t[-1]==a),rx['totals'][a][m])
    for k in aplan['jobs']:
        assert len({allx[k+a]['first']for a in 'NXCS'})==1
        assert (allx[k+'N']['grade']==allx[k+'X']['grade'])==rx['pairs'][k]['ordinary_repeats_grade']
    post=read('postflight.json')
    assert post['profile_unchanged']and len(post['shards'])==2 and post['reserve_unchanged']and not post['remaining_research_engines']
    assert sig('explorer.html')==read('ui.json')['sha256']
    assert all(post['restorations'][k]['returned']for k in ['main','replay','adaptive','branches'])
    return dict(files=len(sums),sessions=len(R),projects=len(jobs),adaptive=len(allx),counts=dict(counts),matches=sum(t['matched']for t in u.values()),
        scores={a:s['delivered']for a,s in res['policies'].items()})
if __name__=='__main__':print(audit(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
