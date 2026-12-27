"""Python 3.11+ offline checks. No CUDA, weights, private data or network needed."""
import json,sys,re,hashlib,math,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import delivery,projects,grader,roll,checks,diagnostic,halves,design,timing,sensitivity,prefixcheck,orders,lessons,parity
def read(f):return json.loads((HERE/f).read_bytes())
def sha(f):return hashlib.sha256((HERE/f).read_bytes()).hexdigest()
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()
def close(a,b):return math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-10)
def training():
    pin=read('before.json')
    assert pin['engine']==read('../d1/identity.json')['release'] and pin['shards']==read('../d1/identity.json')['shards']
    assert read('build.json')['parent']==read('../d1/build.json')['binary']
    assert read('build.json')['patch']==sha('source/score.patch')
    plan=read('plan.json')
    assert digest(plan)==digest(design.plan(read('../d1/teaching.json')))=='b4b1380a44ed1253bc697dbcf19aa6224675483ec446d4021fc1a7ec75c2172e'
    fit=read('step.json')
    assert fit['rank']==8 and fit['steps']==1 and len(fit['shape'])==30
    assert fit['zero_restored'] and fit['checked_zeros']==[v['id']for v in plan['fit']]
    assert sum(t['parameters'] for t in fit['shape'].values())==fit['parameters']==966656
    assert [x['dose']for x in fit['levels']]==list(design.DOSES)
    best=max(r['gain']for r in fit['levels'])
    assert best>0 and fit['chosen']==next(r['dose']for r in fit['levels']if r['gain']>=.90*best)
    for a in fit['levels']:
        assert close(a['mean'],statistics.mean(a['losses']))
        assert close(a['gain'],statistics.mean(x['loss']for x in fit['base_train'])-a['mean'])
    assert [r['loss']for r in fit['loaded_train']]==next(r['losses']for r in fit['levels']if r['dose']==fit['chosen'])
    views=read('export.json');native_keys=set(read('../d1/sidecars.json')['matrices'])
    assert len(native_keys)==30
    for k,t in {**views,**read('small.json')}.items():
        assert native_keys==set(t['matrices'])
        stats=checks.estimate(t['matrices'])
        for j,v in stats.items():assert close(v,t['total'][j]),(k,j)
        assert stats['relative']<.02 and stats['changed']>0
    assert all(s['error2']<=views['fixed']['matrices'][k]['error2']+1e-10 for k,s in views['adaptive']['matrices'].items())
    assert views['fixed']['total']['scales']==0 and views['adaptive']['total']['scales']>0
    return plan
def likelihood(plan):
    b=read('native.json');parts=read('split-records.json')
    assert checks.signcheck(b)
    n=b['native'];base=n['original']
    assert base==n['zero']==n['restored']==parts['native']['back']
    assert n['adaptive']!=base and n['reverse']!=base
    group=read('split-plan.json')['group']
    assert sorted(group)==sorted(read('export.json')['adaptive']['matrices'])
    assert sum(v=='lower'for v in group.values())==15
    all_inputs=plan['fit']+plan['validation']
    assert [c['id']for c in all_inputs]==[x['id']for x in base]
    assert [sum(len(v['positions'])for v in subset)for subset in (base[:12],base[12:])]==[572,186]
    boundary=read('boundary.json')
    for a,c,m in zip(all_inputs,base,boundary['captures'],strict=True):
        assert c['tokens_digest']==m['tokens_digest'] and c['spans']==m['spans']
        assert c['kinds']==['call'if 'tool_calls'in x else 'answer'for x in a['messages']if x['role']=='assistant']
    for mask,m in zip(read('../d1/teaching-masks.json'),boundary['captures'][:12],strict=True):
        assert mask['digest']==m['tokens_digest']and mask['spans']==m['spans']
    traces={r['tag']:r for r in b['traces']+parts['traces']}
    assert len(traces)==10
    assert len({t['binary']for t in traces.values()})==len({t['input']for t in traces.values()})==1
    assert len({traces[k]['index']for k in ('zero','original','restored','split-back')})==1
    assert traces['zero']['view']==read('before.json')['noop']
    for k,x in read('export.json').items():assert traces[k]['view']==x['total']['sha']
    assert traces['split-small']['view']==read('small.json')['small']['total']['sha']
    for data in parts['native'].values():
        for v,r in zip(data,base,strict=True):
            assert r['id']==v['id']and [x[:3]for x in v['positions']]==[x[:3]for x in r['positions']]
    assert diagnostic.calculate(b)==read('diagnosis.json')
    assert halves.summary(b,parts,plan)==read('components.json')
    inspect=read('inspection.json')
    assert checks.by_layer(read('step.json'),read('export.json')['adaptive'])==inspect['layer']
    assert checks.by_role({**n,**parts['native']})==inspect['token_role']
def check_usage(ledger,items):
    expected=[tuple(u[k]for k in ('prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish'))for item in items for u in item['usage']]
    assert all(0<=v[1]<=v[0]<=135168 for v in expected)
    assert ledger['n']==len(expected) and digest(expected)==ledger['sha']
    assert sum(v[2]for v in expected)==ledger['generated']
def live(plan):
    cfg=read('projects.json')
    assert digest(cfg)==digest(projects.plan())=='7ef0f476d44e282614a712959584f9b252edccb3402fe63eb5cf5c6459477c31'
    assert grader.test()
    data=read('observations.json');assert len(data)==112
    tasks=delivery.templates()
    assert not set(c['id']for c in plan['fit']+plan['validation'])&set(tasks)
    seen={}
    for r in data:
        k=r['id'];task=tasks[k]
        assert task['area']==r['area']and task['family']==r['family']
        prompt=r['brief']if r['applied']else''
        card=r['mode']=='brief'
        assert r['applied']==bool(card and r['usage'][0]['finish']=='stop'and 0<len(r['brief'])<=500)
        expected=projects.request(task,'answer',card=prompt,limit=4096-(r['usage'][0]['completion_tokens']if card else 0))
        assert r['request']==digest(expected)
        for call in r['actions']:
            if call['hit']:assert call['action']=='read_notice' and call['id']in projects.CAT and r['area']=='Authority'
        if r['area']=='Database':
            tests=grader.suite(k,r['answer'])
            assert [v['ok']for v in tests]==[x['ok']for x in r['tests']]
        key=delivery.blind_id(k,r['answer'])
        label=(r['grade'],r['note'])
        assert key not in seen or seen[key]==label
        seen[key]=label
        check=delivery.outcome(r,task,seen)
        assert all(r[f]==v for f,v in check.items())
    assert delivery.summarize(data)==read('results.json')
    assert timing.summarize(data)==read('timing.json')
    assert sensitivity.summarize(data)==read('sensitivity.json')
    record=read('production.json');ids=read('before.json')
    assert all(record['same']) and record['order']==cfg['order']
    orig=ids['shards'][sorted(ids['shards'])[0]]
    assert read('final.json')==ids
    assert record['model_after']==ids and record['first_hashes']['base']==orig==record['first_hashes']['back']
    assert record['first_hashes']['active']!=orig and record['second_hash']==ids['shards'][sorted(ids['shards'])[1]]
    assert record['removed']and record['engine']==ids['engine']
    rolls=read('rollouts.json');assert len(rolls['rows'])==24
    assert roll.plan(plan['validation'])==read('roll-plan.json')
    assert checks.rollstats(rolls['rows'])==rolls['stats']
    roll_ids={r['id']for r in read('roll-plan.json')['rows']}
    assert {(t['id'],t['arm'],t['effort'])for t in rolls['rows']}=={(k,a,b)for k in roll_ids for a in ['base','active']for b in ['none','high']}
    for t in rolls['rows']:
        assert t['expected']==[json.loads(m['tool_calls'][0]['function']['arguments'])['code'] for c in plan['validation']if c['id']==t['id'] for m in c['messages']if m.get('tool_calls')]
        assert t['match']==(t['calls']==t['expected'])
        assert t['ok']==(t['meaning']and t['match']and t['elapsed_ms']<=90000 and t['usage'][-1]['finish']=='stop')
    for arm in ['base','active']:
        jobs=[r for r in data if r['arm']==arm]
        assert [(v['id'],v['mode'])for v in jobs]==projects.schedule()
        check_usage(record['receipts'][arm],jobs+[t for t in rolls['rows']if t['arm']==arm])
    back=read('restored.json')
    assert len(back)==len(record['same'])==record['rollback_count']==6
    check_usage(record['receipts']['back'],back)
    assert record['same']==[p==q for p,q in zip(checks.label_control(data[:6]),checks.label_control(back))]
    p=read('prefixes.json')
    assert p['report']==prefixcheck.summarize(p,plan,read('boundary.json'),rolls,data,cfg)
    return data
def wire(plan):
    x=read('wire.json')
    assert x['policy']==orders.design(plan)
    reader=x['build'];prev=read('build.json')
    assert reader['parent']==prev['binary'] and reader['prior']==prev['current']
    assert reader['patch']==sha('source/client-order.patch')and reader['lock']==prev['lock']
    for key,raw in x['raw'].items():
        tr=x['traces'][key]
        assert tr['binary']==reader['binary'] and tr['rows']==len(raw)
        assert tr['input']==digest(orders.jobs(plan)[:len(raw)])
        assert tr['view']==(read('export.json')['adaptive']['total']['sha']if key=='adaptive'else None)
        if key!='back':
            assert x['summary'][key]==orders.check(raw,key,plan,read('native.json'),read('prefixes.json'))
    a,b=x['raw']['original'],x['raw']['adaptive']
    assert [r['tokens']for r in a]==[r['tokens']for r in b]
    assert x['raw']['back']==a[:26]
    course=read('lessons.json')
    assert course==lessons.propose(read('projects.json'),read('observations.json'))
    assert parity.check(read('parity.json'),plan,course,x,read('prefixes.json'))
def main():
    if not __debug__:raise SystemExit('Do not use Python optimization')
    for f,h in read('checksums.json').items():
        assert (HERE/f).resolve().is_relative_to(HERE)and sha(f)==h,f
    plan=training();likelihood(plan);data=live(plan)
    view=(HERE/'index.html').read_text('utf8')
    v=json.loads(re.search(r'<script type="application/json" id="study">(.*?)</script>',view).group(1))
    assert v['rows']==data and v['totals']==read('results.json') and v['rolls']==read('rollouts.json')['rows']
    assert v['tasks']==read('projects.json')['cases']and v['review']==read('sensitivity.json')
    assert v['components']==read('components.json')['summary']and v['rollback']==read('production.json')['same']
    wire(plan)
    x=read('wire.json')
    assert v['order']['summary']==x['summary'] and v['order']['meta']==x['policy']
    for arm in ('original','adaptive'):
        assert len(v['order']['samples'][arm])==6
        for row in x['raw'][arm][20:]:
            label,keys=row['id'].split('-')
            assert v['order']['samples'][arm][label][keys]==(row['top'][0]==orders.TOKEN)
    print('D2 verified: 30 projections, ten fixed scoring passes, 758 reference positions each, 112 paired jobs, 24 live tool cases, six restoration checks, 288 order probes and 32 unfitted proposals.')
if __name__=='__main__':main()
