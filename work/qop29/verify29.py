"""Recompute outcomes from anonymized receipts and finite project judgments. Offline Python 3.11+."""
from pathlib import Path
import sys,json,hashlib,re,runpy,collections
def check(path):
    if not __debug__:raise RuntimeError('Use Python without optimization to retain assertions')
    root=Path(path).resolve(strict=True)
    sha=lambda f:hashlib.sha256((root/f).read_bytes()).hexdigest()
    rd=lambda f:json.loads((root/f).read_bytes())
    checks=(root/'SHA256SUMS').read_text('utf8').splitlines()
    for line in checks:
        h,p=line.split('  ',1)
        assert (root/p).resolve().is_relative_to(root)and sha(p)==h,p
    main=rd('protocol.json');release=rd('release.json');arms=release['arms'];jobs=rd('projects.json')
    assert len(jobs)==32 and sum(len(v['prompts'])for v in jobs.values())==35
    assert set(jobs)=={i for d in main['groups']for i in d['ids']}
    assert [g['arms']for g in main['groups']]==['ABC','BCA','CAB']
    for f,h in main['scripts'].items():assert h==sha('source/'+f)
    assert sha('source/loops29.py')==rd('followup-plan.json')['instrument']
    assert sha('source/long29.py')==rd('long-plan.json')['code']
    observations=rd('observations.json');lanes=rd('batches.json')
    assert set(observations)=={k+t for k in jobs for t in arms}
    assert len({v['placement']for v in lanes.values()})==1
    for lane,v in lanes.items():
        config=v['config'];calls=[]
        assert config['cache_ram']==4096 and config['kv']=='q8' and config['ctx']==135168 and config['policy']['frozen']
        for key in v['ids']:
            t=key[-1];z=observations[key]
            assert z['batch']==lane
            assert config['variant']==('r4'if t in 'BC'else 'base') and config['separate_channels']==(t in 'CD')
            assert z['initial']=={f:hashlib.sha256(x.encode()).hexdigest()for f,x in jobs[key[:2]]['files'].items()}
            u=z['attempt']
            for f,x in u['files'].items():assert z['after'][f]==hashlib.sha256(x.encode()).hexdigest()
            if u.get('checks')and u['checks']['passed']:
                assert all(x['passed']for x in u['checks']['cases'])
                assert len(u['checks']['cases'])==len(rd('criteria.json')['tests'][key[:2]]['cases'])
            for tr,e in zip(z['telemetry'],u['turns'],strict=True):
                assert tr['file_changes']==e['edits'] and tr['initial']==tr['calls'][0]['sha256']
                for c in tr['calls']:
                    assert c['ordinal']==len(calls)
                    calls.append(c['engine'])
                assert all(a['guide']==(t in 'CD')for a in tr['choices'])
        assert v['ledger']==calls and v['signals']['requests']==len(calls)
    matched=sum(observations[k+'A']['telemetry'][0]['initial']==observations[k+'B']['telemetry'][0]['initial']for k in jobs)
    assert matched==rd('input-match.json')['AB']['first_equal']
    fn=runpy.run_path(str(root/'score29.py'))['aggregate']
    q=fn(root)
    assert q==rd('primary.json')
    assert q['gate']['passes']==('D'in arms)
    assert fn(root,arms)==rd('results.json')
    for t in 'AB':
        a=rd(f'long-{t}.json')
        assert a['replies'][0]['input']==131072 and a['replies'][0]['cached']==0
        assert len(a['replies'])==3 and a['replies'][0]['request']==rd('long-A.json')['replies'][0]['request']
        for (question,gold),b,c in zip(rd('long-plan.json')['questions'],a['replies'],a['usage'],strict=True):
            assert (b['input'],b['cached'],b['output'])==(c['prompt_tokens'],c['cached_tokens'],c['completion_tokens'])
            assert b['exact']==(b['text'].strip()==gold)
            assert b['fields']==(re.findall(r'\b(?:[A-Z]{2}-\d+|\d+)\b',b['text'].upper())==gold.split())
    assert rd('short-plan.json')['driver']==sha('source/short29.py')
    for t in 'AB':
        s=rd('short-'+t+'.json')
        assert all(r['input']<1024 for r in s['replies'])
        for k in 'AB':
            assert sorted(q['turn'] for q in s['replies']if k in q['matching_histories'])==[0,1,2]
        assert [x['request']for x in s['replies']]==[x['request']for x in rd('short-A.json')['replies']]
        for r in s['replies']:
            assert r['exact']==(r['text'].strip()==rd('long-plan.json')['questions'][r['turn']][1])
    assert sorted(rd('followup-ids.json'))==sorted(rd('followup.json'))
    for k,v in rd('followup.json').items():
        assert v['first_match']==(v['telemetry'][0]['initial']==observations[k+'C']['telemetry'][0]['initial'])
        assert sum(c.get('restart',False)for r in v['telemetry']for c in r['choices'])==v['extra_rounds']
    assert sha('source/paired29.py')==rd('paired-plan.json')['code']
    assert sorted(rd('paired.json'))==sorted(rd('followup-ids.json'))
    for k,x in rd('paired.json').items():
        a,b=x['off'],x['on']
        cut=next((j for j,c in enumerate(b['calls'])if c['raised']),None)
        assert x['trigger']==cut and x['first_equal']==(a['first']==b['first'])
        assert x['prior_equal']==(a['calls'][:cut]==b['calls'][:cut])
    for k,v in rd('alignment.json').items():
        assert v['equal_engine_fingerprints']==(v['engine_before'][0]==v['engine_before'][1])
    post=rd('postflight.json')
    assert 'short'in post['intervals'];assert all(post[z]for z in ['ordinary_restored','reserve_unchanged','weights_unchanged','profile_unchanged'])
    assert sha('explorer.html')==rd('ui.json')['sha256']and not rd('ui.json')['errors']
    return dict(files=len(checks),projects=len(jobs),attempts=len(observations),model_calls=sum(len(v['ledger'])for v in lanes.values()),
        exact_openings=matched,full={t:r['pass']for t,r in rd('results.json')['totals'].items()},screen=q['gate']['passes'])
if __name__=='__main__':print(check(Path(__file__).resolve().parent))
