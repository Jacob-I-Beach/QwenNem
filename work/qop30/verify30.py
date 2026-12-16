"""Audit the published sampling study with the Python standard library, offline."""
from pathlib import Path
import json,hashlib,runpy,math,collections,sys
def check(where):
    if not __debug__:raise RuntimeError('Run without -O')
    where=Path(where).resolve(strict=True)
    def rd(n):return json.loads((where/n).read_bytes())
    def sha(n):return hashlib.sha256((where/n).read_bytes()).hexdigest()
    lines=(where/'SHA256SUMS').read_text('utf8').splitlines()
    for line in lines:
        h,name=line.split('  ',1)
        assert (where/name).resolve().is_relative_to(where)and h==sha(name),name
    p=rd('protocol.json');cases=rd('projects.json');rubric=rd('criteria.json')
    assert sha('projects.json')==p['tasks']and sha('criteria.json')==p['criteria']
    assert len(cases)==12 and set(cases)==set(rubric)
    assert {k for b in p['blocks']for k in b['ids']}==set(cases)
    assert all(set(b['order'])==set('GJKL')for b in p['blocks'])
    for name,h in p['code'].items():assert h==sha('source/'+name)
    def setting(m):
        q={}if m=='greedy'else p['samplers'][m]
        return dict(temp=q.get('temperature',0),top_p=q.get('top_p',1),top_k=q.get('top_k',0),min_p=0,
           presence=q.get('presence_penalty',0),frequency=0,repeat=1)
    assert setting('thinking')['temp']==1 and setting('thinking')['top_k']==20 and setting('thinking')['top_p']==.95
    assert setting('direct')['presence']==1.5 and setting('direct')['temp']==.7 and setting('direct')['top_p']==.8
    for study in ['smoke','direct']:
        x=rd(study+'.json')
        assert x['config']['engine']==p['exe']
        for q,s,u in zip(x['rows'],x['applied'],x['ledger'],strict=True):
            assert q['sampler']==s==setting(q['mode'])
            assert q['generated']==u['completion_tokens']and q['input']==u['prompt_tokens']
    rows=rd('evidence.json');start={};counts=collections.Counter()
    for i,block in enumerate(p['blocks']):
        for arm in block['order']:
            group=rd('batches/'+str(i)+arm+'.json')
            cfg=group['config']
            assert cfg['engine']==p['exe']and cfg['fixed']and cfg['slots']==963 and cfg['cache_ram']==4096 and cfg['ctx']==135168
            assert group['tickets']==[k+arm for k in block['ids']]
            calls=[]
            for key in group['tickets']:
                k=key[:2];m=rows[key]
                assert m['initial']=={f:hashlib.sha256(x.encode()).hexdigest()for f,x in cases[k]['files'].items()}
                if m['grade']['delivered']:
                    assert len(m['telemetry'])==len(cases[k]['prompts'])and all(b['wall']<=90.3 for b in m['telemetry'])
                if 'test'in rubric[k]:
                    checks=m['attempt']['checks']
                    assert checks['passed']==all(b['passed']for b in checks['cases'])
                    assert len(checks['cases'])==len(rubric[k]['test']['cases'])
                first=m['telemetry'][0]['calls'][0]['original30']
                assert first and start.setdefault(k,first)==first
                for f,body in m['attempt']['files'].items():assert hashlib.sha256(body.encode()).hexdigest()==m['after'][f]
                for e in m['telemetry']:calls.extend(e['calls'])
            assert group['ledger']==[q['engine']for q in calls]
            for q,s in zip(calls,group['sampling'],strict=True):
                assert q['sampler']==s and q['submitted30']==q['sha256']
                if q['phase']=='ordinary':
                    mode='greedy'if arm=='G'else'thinking'
                    assert s==setting(mode)and q['effort']=='xhigh'
                    assert q['seed30']==dict(zip('GJKL',[p['seeds'][0],*p['seeds']]))[arm]
                    assert q['token_limit']==32768 and q['budget']is None
                    counts[mode]+=1
                else:counts['helpers']+=1
    assert rd('confirmation.json')['calls']==counts and len(start)==12
    assert sha('source/extended30.py')==rd('timer-plan.json')['code']
    assert rd('timer-check.json')==dict(old='deadline',adjusted='end_turn',elapsed_simulated=105)
    ids=rd('extended-ids.json')
    assert set(ids)=={k[:2]for k,v in rows.items()if any(t['stop']=='deadline'for t in v['attempt']['turns'])}
    wide=rd('extended.json')
    assert set(wide)=={k+t for k in ids for t in 'GJKL'}
    for k in ids:assert len({wide[k+t]['opening']for t in 'GJKL'})==1
    if ids:
        for t in 'GJKL':
            v=rd('extended-batches/'+t+'.json');flat=[c for k in v['tickets']for c in wide[k]['calls']]
            assert [c['engine']for c in flat]==v['ledger']and [c['sampler']for c in flat]==v['sampling']
            assert all(c['sampler']==setting('greedy'if t=='G'else'thinking')for c in flat if c['phase']=='ordinary')
    assert set(wide)==set(rd('extended-grades.json'))
    assert sha('source/trial30.py')==rd('trial-plan.json')['script']
    preview=rd('trial.json')
    assert len(preview)==8 and set(preview)==set(rd('trial-grades.json'))
    for i in range(2):
        for t in 'XH':
            z=rd('trial-batches/'+str(i)+t+'.json')
            calls=[c for name in z['tags']for c in preview[name]['calls']]
            assert [c['engine']for c in calls]==z['ledger']and [c['sampler']for c in calls]==z['sampling']
            for c in calls:
                if c['phase']=='ordinary':assert c['sampler']==setting('thinking')and c['effort']==('high'if t=='H'else'xhigh')
    for n in ['preview','ordinary']:
        info=rd(n+'.json')
        for q in info['packets']:
            if n=='preview' and q['reasoning_effort']=='xhigh':assert q['temperature']==1 and q['top_k']==20 and q['top_p']==.95
            else:assert 'temperature'not in q
    post=rd('postflight.json')
    assert post['engine']==p['exe']and post['original_shards']==p['reference']
    assert post['profile_intact']and post['ordinary_restored']and post['reserve_intact']
    assert post['separate_runtime']['hook']==sha('source/preset30.js')
    assert rd('preview.json')['profile']==post['separate_runtime']['new']
    x=rd('tensor-check.json')
    assert x['headers']==912 and x['metadata']==dict(top_k=20,temp=1,top_p=.95)
    n=x['groups']['attn_qkv_gate.weight']['elements']
    assert x['candidate']['q6_extra']==n/256*(210-176)/2**20
    assert x['candidate']['q8_extra']==n*(34/32-176/256)/2**20
    assert runpy.run_path(str(where/'checks30.py'))['check'](where)==rd('hindsight.json')
    stats=runpy.run_path(str(where/'scores30.py'))['aggregate'](where)
    assert stats==rd('results.json')
    assert rd('ui.json')['sha256']==sha('explorer.html')and rd('ui.json')['network']==0
    return dict(files=len(lines),matched_projects=len(start),main_attempts=len(rows),main_requests=sum(counts.values()),
        longer_attempts=len(wide),preview_attempts=len(preview),direct=64,control=stats['arms']['G']['delivered'],
        sampled=stats['arms']['sampled']['delivered'],screen=stats['gate']['passes'])
if __name__=='__main__':print(check(Path(__file__).resolve().parent))
