"""Offline D1 audit, Python 3.11+ with SQLite. No model, external packages or network."""
import sys,json,hashlib,re,collections
from pathlib import Path
if not __debug__:raise SystemExit('Use without Python optimization')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import tasks,protocol,judge,score,focus,catalog,repair,finish_choice,signals,secondary
from protocol import digest
def read(f):return json.loads((HERE/f).read_bytes())
def sha(f):return hashlib.sha256((HERE/f).read_bytes()).hexdigest()
def verify_usage(rows,checks):
    us=[v for r in rows for v in (r['usage']if isinstance(r['usage'],list)else [r['usage']])]
    assert all(0<=v['cached_tokens']<=v['prompt_tokens']<=135168 and v['completion_tokens']>=0 for v in us)
    receipts=[tuple(v[k]for k in ('prompt_tokens','cached_tokens','completion_tokens','finish','prefill_ms','decode_ms'))for v in us]
    assert len(us)==checks['n']and digest(receipts)==checks['fingerprint'] and sum(v[2]for v in receipts)==checks['generated']
def menu(r,k):
    assert all(not p['hit']or(p['name']=='get_bulletin' and p['code']in tasks.bulletins)for p in r['calls'])
    got=[p['code']if p['hit']else 'invalid'for p in r['calls']]
    assert r['route']==(got==([k['lookup']]if k['lookup']else []))
    assert r['passed']==(r['tag']=='ok' and r['route']and r['finish']=='stop'and r['ms']<=90000)
def probes():
    spec=read('probe-plan.json')
    assert digest(spec)=='68dbb65f18596c01b95058c010711b0a0f516b28ed82c1183b8d78ae4fb6c9fd'
    assert spec['cases']==focus.design()
    cells=read('mechanism.json')
    assert len(cells['items'])==96 and len(cells['swaps'])==720
    assert len(cells['pairing'])==48 and all(p['same_length']and len(p['changes'])==1 for p in cells['pairing'])
    assert cells['expected']==cells['control_equal']==cells['donor_equal']==144 and cells['excluded']==[]
    assert len({(r['name'],r['layer'],r['part'])for r in cells['swaps']})==720
    x=read('export-results.json')
    assert x['native_parent_match']==x['identical']==100
    assert len(x['trials'])==100 and x['provenance'][1]['index']==x['provenance'][2]['index']
    assert x['top_changed']==sum(t['base']['top']!=t['reencoded']['top']for t in x['trials'])
    assert x['pair_changed']==sum((t['base']['gap']>0)!=(t['reencoded']['gap']>0)for t in x['trials'][:96])
    rec=read('sidecars.json')
    assert len(rec['matrices'])==30 and rec['different_bytes']==sum(t['changed']for t in rec['matrices'].values())
    assert rec['total_bytes']==sum(t['bytes']for t in rec['matrices'].values())
    obs={v['id']:v for v in cells['items']}
    for row,w,expected in zip(cells['items'],x['trials'],focus.design()):
        assert row['id']==w['id'] and row['pair']==w['base']['p'] and all(row[k]==v for k,v in expected.items())
        assert row['correct']==(row['pair'][row['expected']-1]>row['pair'][2-row['expected']])
        assert row['direct']==(row['top']==row['expected']+15)
    for v in cells['swaps']:
        k=v['name'];donor=k[:-1]+str(1-int(k[-1]));sign=1 if obs[k]['expected']==1 else -1
        gap=lambda p:(p[0]-p[1])*sign
        assert v['before']==gap(obs[k]['pair']) and v['after']==gap(v['pair']) and v['donor']==gap(obs[donor]['pair'])
        assert v['flip']==(signals_pref(v['pair'])!=signals_pref(obs[k]['pair']))
        if v['part']=='same':assert v['pair']==obs[k]['pair']
        if v['part']=='opposite':assert v['pair']==obs[donor]['pair']
    assert read('signals.json')==signals.summarize(cells)
def signals_pref(p):return (p[0]>p[1])-(p[0]<p[1])
def primary():
    lab=read('frozen.json')
    assert digest(lab)=='802a71c1e478659ee9784adaf41f3017abbea0f5e3442aac4ffbaed6323af39e'
    rendered=protocol.project(tasks,HERE)
    # Three frozen files originally had an additional blank line.
    for f in rendered['files']:
        rendered['files'][f]=hashlib.sha256((HERE/f).read_bytes()+b'\n').hexdigest()
    assert digest(rendered)==digest(lab) and judge.tests()
    by={r['id']:r for r in tasks.cases}
    data=read('runs.json')
    assert len(data)==len(lab['schedule'])==76
    for r,(k,arm)in zip(data,lab['schedule']):
        assert (k,arm)==(r['id'],r['arm'])
        c=by[k]
        assert digest(protocol.payload([dict(role='user',content=tasks.prompt(c,arm))],tasks.tools(c)))==r['first_request']
        menu(r,c)
        if c['group']=='SQL':
            checks=judge.suite(c['family'],c['variant'],r['reply'])
            assert [q['ok']for q in checks]==[q['ok']for q in r['tests']]
            assert r['core']==all(q['ok']for q in checks)
        assert r['core']==(r['tag']in('ok','format','support')) and r['supported']==(r['tag']in('ok','format'))
    assert read('results.json')==score.summary(data)
    verify_usage(data,read('receipts.json')['main'])
    assert len(read('receipts.json')['driver_failure'])==2
    assert read('correction.json')['id']=='factory1'
    return by,data
def secondary_trials(by,data):
    for f,maker,sig in [('menu-lock.json',catalog.spec,'73da3ed2041e4d93ed7e95c1e12e0b127a765a7da70066bb7d813f2b7dd2f623'),
        ('repair-lock.json',lambda:repair.plan(data),'2bd09d9eb26c671360a09e831e4b850f4ea1655c5fb0f92026be6b2b99efe0d0'),
        ('choice-lock.json',finish_choice.lock,'a680a1779959baec65a24a9b079aecba21fa38f94bb4cfb082c1cf041c4352cc')]:
        assert digest(read(f))==digest(maker())==sig
    for k,n,fn in [('menu',32,secondary.menu_summary),('repair',20,secondary.repair_summary),('choices',24,secondary.choice_summary)]:
        b=read(k+'.json');rows=b['rows']
        assert len(rows)==n and b['stats']==fn(rows)
        verify_usage(rows,b['checks'])
    for r,t in zip(read('menu.json')['rows'],catalog.plans()):
        assert r['id']==t['name']and r['arm']==t['condition']
        assert digest(protocol.payload([dict(role='user',content=t['text'])],t['tools']))==r['first_request']
        menu(r,by[r['id']])
    for r,(k,mode)in zip(read('repair.json')['rows'],repair.plan(data)['order']):
        assert r['id']==k and r['arm']==mode and digest(repair.request(k,mode,data))==r['first_request']
        first=next(x for x in data if x['id']==k and x['arm']=='first')
        assert first['passed']==r['initial'] and first['ms']==r['first_ms']
        if 'tests'in r:assert (r['tag']=='ok')==all(x['ok']for x in judge.suite(by[k]['family'],by[k]['variant'],r['reply']))
        assert r['passed']==(r['tag']=='ok'and r['finish']=='stop'and r['ms']<=90000)
    for t,r in zip(finish_choice.lock()['schedule'],read('choices.json')['rows']):
        assert t['id']==r['id']and t['effort']==r['effort']and r['request_hash']==digest(finish_choice.request(t))
        assert r['strict']==(r['reply']==str(t['expected']) and r['usage']['finish']=='stop')
def additional():
    import dated,wording
    assert digest(dated.design())==digest(read('dated-lock.json'))=='0ef0032a841b1520f791d583cf6d30ea842e71cb89118f3fbf9e5934e9afd43d'
    assert digest(wording.plan())==digest(read('wording-lock.json'))=='89fd02cc9b79802ec7264b7e8e63a955492e6d6fb4749f9253de14a1141684fc'
    for name,spec in [('dated',dated.design()['plan']),('wording',wording.plan())]:
        data=read(name+'.json')
        assert len(data['rows'])==len(spec)
        for t,v in zip(spec,data['rows']):
            assert all(v[k]==x for k,x in t.items())
            if name=='dated':
                score=dated.classify(t,v['reply'])
                assert v['right']==score['right'] and v['only']==score['only']
            else:assert v['strict']==(v['reply']==str(t['expected']) and v['receipt']['finish']=='stop')
        if name=='dated':assert data['scores']==dated.summary(data['rows'])
        verify_usage([{'usage':q['receipt']}for q in data['rows']],data['check'])
def weight_checks(data):
    ident=read('identity.json');f=read('match.json')
    assert ident['release']==read('../cross-app/builds.json')['release_windows'] and ident['revision']==read('../../Qwen4-weight-transfer/lineage.json')['revision']
    assert ident['shards']=={k:x['sha256']for k,x in read('../../Qwen4-weight-transfer/lineage.json')['shards'].items()}
    assert f['adapter_sha256']==read('../../Qwen4-student-r2/lineage.json')['adapter']['sha']
    assert len(f['checked'])==6 and f['verified'] and sum(s['matrices']for s in f['checked'].values())==516
    assert all(s['closer']==s['matrices']and s['before']>s['after'] and abs(s['coefficient']-1)<.15 for s in f['checked'].values())
    extra=read('stock32.json')
    assert len(extra['extra'])==96 and extra['revision']==ident['stock_revision']
    assert sha('source/boundaries.patch')==read('build.json')['patch']
    zero=read('zero.json')
    assert read('precision.json')==secondary.deeper(zero)
    assert len(zero['tests'])==4 and zero['inputs']==196
    assert zero['unchanged']and all(t['max_logit_error']==t['max_state_error']==0 and t['live_left']==42 and t['live_right']==0 for t in zero['tests'])
    assert all(sum(g['parameters']for g in t['gradient'].values())==zero['params']for t in zero['tests'])
    sys.path.insert(0,str(HERE/'source'))
    import course
    samples=course.course(data)
    masks=read('teaching-masks.json')
    assert course.audit(samples)and samples==read('teaching.json')and len(masks)==12
    for m,s in zip(masks,samples):
        assert m['id']==s['id']and len(m['spans'])==sum(y['role']=='assistant'for y in s['messages'])
        assert m['assistant']==sum(b-a for a,b in m['spans'])and all(0<a<b<=m['tokens']for a,b in m['spans'])
def main():
    for filename,hash_ in read('checksums.json').items():
        assert (HERE/filename).resolve().is_relative_to(HERE)and sha(filename)==hash_,filename
    by,data=primary()
    probes();secondary_trials(by,data);additional();weight_checks(data)
    view=(HERE/'index.html').read_text('utf8')
    payload=json.loads(re.search(r'<script id="observations" type="application/json">(.*?)</script>',view).group(1))
    assert payload['runs']==data and payload['signals']==read('signals.json')and payload['repairs']==read('repair.json')['rows']
    print('D1 checked: 76 core study attempts, 116 follow-up trials, 100 native controls, 720 activation trials, 516 reconstruction comparisons and 12 teaching masks.')
if __name__=='__main__':main()
