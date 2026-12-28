"""Independent checks on staged synthetic metrics, using the Python standard library."""
import sys,math,hashlib,json,re,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cases,course,puzzles,database,metrics,score,decisions,diagnostics,paths,novel
def read(f):return json.loads((HERE/f).read_bytes())
def sha(p):return cases.hashbytes((HERE/p).read_bytes())
def eq(a,b,rel=1.e-5):
    return math.isclose(a,b,rel_tol=rel,abs_tol=1.e-7)
def setup():
    assert puzzles.test() and database.test()
    assert cases.signature(cases.schedule_plan())==cases.signature(read('cases.json'))==read('pin.json')['protocol']=='2ad6b89e1b09b13869b0d0819750f1436a4c7a212bf9b978a1b5d23d82b3adef'
    assert read('pin.json')['protocol']==read('d3-plan.json')['protocol']
    for f,h in read('d3-plan.json')['files'].items():
        path=(HERE/f)if (HERE/f).is_file()else HERE/'source'/f
        # Remove one trailing blank line for publication, add it back to verify the sealed source.
        assert cases.hashbytes(path.read_bytes()+(b'\n' if f=='export.py'else b''))==h,f
    for f,h in read('pin.json')['files'].items():assert sha(f if (HERE/f).exists()else 'source/'+f)==h
    train=read('course.json')
    assert course.sig(train)==course.sig(course.settings(course.build(read('../d2/lessons.json'))))=='d635d38aebda0e7d961f1b6f9eed42dcda9d9a107f0d548f73725afbd107c7e4'
    assert set(x['messages'][0]['content']for x in train['rows']).isdisjoint(x['prompt']for x in cases.items)
    assert set(x['tools'][0]['function']['name']for x in train['rows']).isdisjoint(x['name']for x in cases.sources.values())
    assert len(train['rows'])==32 and len(set(x['name']for x in train['rows']))==16
    for a,b in zip(train['rows'][::2],train['rows'][1::2]):
        assert a['tools']==b['tools'] and course.sig(a['tools'])!=course.sig(b['tools']) and a['messages']==b['messages']
    par=read('parity.json');assert len(set(par['programs'].values()))==1
    assert len(par['reference'])==48 and len(par['tests'])==68
    for t,p in zip(cases.schedule(),par['tests']):
        payload=cases.body(score.lookup[t['id']],t['order'],t['effort'])
        assert p['wire']==cases.hashbytes(json.dumps(payload).encode())
    return train
def train_checks(train):
    saved=read('fit.json')
    assert saved['off_equal'] and saved['allocated_mib']>0
    allnames={v for v in read('../d2/export.json')['adaptive']['matrices']}
    assert len(allnames)==30
    for arm in train['arms']:
        step=read(arm+'-step.json')
        assert {v['key']for v in step['shape'].values()}==allnames
        assert step['scalars']==966656 and step['reload']
        ids=step['indices']
        assert ids==list(range(0,32,1 if arm=='varied'else 2))
        if arm=='imitate':
            assert step['dose']==train['dose'] and len(step['losses'])==16
        else:
            assert step['initial']==[saved['score'][i]for i in ids]
            s=[1 if train['rows'][i]['required']else -1 for i in ids]
            assert step['signs']==s
            required=[a*max(0,train['margin']-a*b)for a,b in zip(s,step['initial'])]
            assert required==step['target_change']
            lam=train['ridge']*statistics.mean(line[i]for i,line in enumerate(step['gram']))
            assert eq(step['ridge'],lam)
            for j,line in enumerate(step['gram']):
                assert eq(sum(u*v for u,v in zip(step['alpha'],line))+step['alpha'][j]*lam,required[j])
            delta=step['predicted_delta']
            best=sum(u*v for u,v in zip(required,delta))/sum(x*x for x in delta)
            limit=max(q['relative']for q in step['shape'].values())
            assert eq(step['dose'],min(best,train['dose']/limit)) and step['dose']>0
            assert all(eq(a+b*step['dose'],z)for a,b,z in zip(step['initial'],delta,step['estimated']))
        export=read('exports.json')[arm]
        assert set(export['matrices'])==allnames
        stats=export['total']
        for k in ('actual2','desired2','dot','base2','error2','changed','scales'):
            assert eq(stats[k],sum(r[k]for r in export['matrices'].values()))
        assert stats['changed']>0 and stats['dot']>0 and 0<stats['relative']<.02
        assert eq(stats['relative'],math.sqrt(stats['actual2']/stats['base2']))
        assert eq(stats['cos'],stats['dot']/math.sqrt(stats['actual2']*stats['desired2']))
        assert eq(stats['saved_error'],1-stats['error2']/stats['desired2'])
def native_checks(train):
    data=read('native.json');par=read('parity.json')
    control=read('control.json')
    assert control['ok']
    runs=control['runs']
    assert len(runs)==7 and len({runs[t]['index']for t in ('original','zero','back')})==1
    assert {v['binary'] for v in runs.values()}=={read('../d2/wire.json')['build']['binary']}
    assert runs['zero']['view']==read('before.json')['noop']
    full=[course.native(r)for r in train['rows']]
    assert runs['train']['input']==cases.digest(full)
    assert all(runs[a]['input']==cases.digest([dict(r,d2_score=True) for r in full])for a in ('original','zero','back',*train['arms']))
    assert set(data)=={'original',*train['arms']}
    for arm,rows in data.items():
        if arm!='original':assert runs[arm]['view']==read('exports.json')[arm]['total']['sha']
        for i,(r,ref)in enumerate(zip(rows,train['rows'],strict=True)):
            assert r['id']==ref['id']
            t=data['original'][i]
            assert [k[:3]for k in r['positions']]==[k[:3]for k in t['positions']]
            assert all(len(x)==6 and x[4]>=0 and x[5]>=0 for x in r['positions'])
            assert (r['positions'][0][2]==course.TOKEN)==ref['required']
            prefix=[v['prefix'] for v in par['reference'] if v['owner'][0]==i]
            for j,((a,b),v)in enumerate(zip(t['spans'],prefix,strict=True)):
                assert t['tokens'][:a]==v
                assert [[k,j,t['tokens'][k]]for k in range(a,b)]==[x[:3]for x in r['positions']if x[1]==j]
    assert metrics.summarize_native(data,train)==read('learning.json')
    assert read('paths.json')==paths.compare(train,{k:read(k+'-step.json')for k in ('single','varied')},data,read('nonlinear.json'),read('fit.json'))

def validate_observations():
    data=read('responses.json');back=read('restore.json')
    assert len(data)==252 and len(back['records'])==6
    reviews=read('labels.json')
    par=read('parity.json')['tests']
    used=set()
    for arm in score.arms+['restored']:
        inputs=[r for r in data if r['arm']==arm]if arm!='restored'else back['records']
        expect=[(n,t) for n,t in enumerate(cases.schedule(),1)if arm!='single'or score.lookup[t['id']]['domain']=='Tools']
        if arm=='restored':expect=expect[:6]
        for r,(i,t) in zip(inputs,expect,strict=True):
            assert r['arm']==arm and r['index']==i and all(r[k]==v for k,v in t.items())
            assert r['wires'][0]==par[i-1]['wire'] and r['usage'][0]['prompt_tokens']==par[i-1]['length']
            assert len(r['wires'])==len(r['usage'])and 1<=len(r['usage'])<=3
            assert sum(u['completion_tokens']for u in r['usage'])<=(4096 if t['effort']=='high'else 768)
            for a in r['actions']:
                tools=cases.sources.get(r['family'],{})
                actual=bool(tools and a['name']==tools['name']and a['argument']in tools['library'])
                assert actual==a['hit']and a['turn']<len(r['usage'])
                assert a['result']==(tools['library'][a['argument']]if actual else 'This entry is absent from this snapshot.')
            if not score.automated(r):used.add(r['key'])
            audit=score.audit(r,reviews)
            assert all(r[k]==v for k,v in audit.items())
        ledger=back['receipts'][arm]
        vec=[[u[k]for k in ('prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish')]for r in inputs for u in r['usage']]
        assert len(vec)==ledger['n'] and cases.digest(vec)==ledger['sha'] and ledger['outputs']==sum(v[2]for v in vec)
        assert all(0<=v[1]<=v[0] for v in vec)
        if arm=='frozen':
            paused=read('pause.json')
            cut=ledger['first_requests']
            assert ledger['segment_end']==37 and len(ledger['unscored'])==6 and cut==54
            assert ledger['first_digest']==cases.digest(vec[:cut])
            assert sum(len(r['usage'])for r in inputs[:37])==54
            for row in inputs[:37]:
                original={k:v for k,v in row.items()if k in ('id','order','effort','ms','usage','actions','answer','wires')}
                report=(json.dumps(original,indent=2,ensure_ascii=False)+'\n').encode()
                assert cases.hashbytes(report)==paused['results'][f"{row['index']:03d}.json"]
            assert len(ledger['resume_config'])==2 and 'mtp 0 (flag)'in ledger['resume_config'][-1]
    assert used==set(reviews)
    assert back['comparisons']==[score.disposition(x)==score.disposition(y)for x,y in zip(data[:6],back['records'],strict=True)]
    sql=[dict(arm=r['arm'],id=r['id'],key=r['key'],**database.assess(r['id'],r['answer']))for r in data if r['domain']=='SQL']
    assert len(sql)==18 and json.loads(json.dumps(sql))==read('checks-sql.json')
    assert read('results.json')==score.summarize(data)
    assert read('comparisons.json')==metrics.experiments(data)
    assert read('decisions.json')==decisions.inspect(data)
    assert read('diagnostics.json')==diagnostics.followup(data)
    return data
def identity():
    orig=read('before.json')
    assert orig==read('../d2/final.json')==read('after.json')
    first,last=list(sorted(orig['shards']))
    paused=read('pause.json');res=read('before-run.json')
    assert paused['next']==38 and paused['trial']==cases.schedule()[37]
    assert paused['plan']==sha('cases.json') and paused['training']==sha('course.json')
    assert res['identity']['frozen']==res['identity']['frozen_part2']
    assert paused['first']==res['identity']['frozen']['first']
    assert res['resume']['start']==38 and res['resume']['unscored']==1
    for step in ('before','after'):
        loaded=read(step+'-run.json')
        assert loaded['removed'] and loaded['engine']==orig['engine'] and loaded['second']==orig['shards'][last]
        ids=loaded['identity']
        for label,d in ids.items():
            if label in ('base','restored'):
                assert d==dict(first=orig['shards'][first],view=orig['noop'])
            elif label in ('frozen','frozen_part2'):
                assert d['first']==read('../d2/production.json')['first_hashes']['active']
                assert d['view']==read('../d2/export.json')['adaptive']['total']['sha']
            else:
                assert d['first']!=orig['shards'][first]and d['view']==read('exports.json')[label]['total']['sha']
def main():
    if not __debug__:raise RuntimeError('Requires assertions enabled.')
    for name,v in read('checksums.json').items():
        assert (HERE/name).resolve().is_relative_to(HERE)and sha(name)==v,name
    cfg=setup();train_checks(cfg);native_checks(cfg);identity()
    data=validate_observations()
    transfer=read('transfer.json')
    base=transfer['raw']['base']
    assert transfer['restore']==base[:4] and len(base)==24
    assert transfer['checks']==novel.table(transfer['raw'],transfer['replay'],data)
    for arm,trial in transfer['traces'].items():
        assert trial['binary']==read('../d2/wire.json')['build']['binary']
        assert trial['input']==cases.digest(novel.items()[:trial['rows']])
        assert trial['view']==(read('exports.json')['varied']['total']['sha'] if arm=='varied'else None)
    for native in transfer['raw'].values():
        for prompt,entry in zip(native,read('parity.json')['tests'][44:],strict=True):
            assert cases.digest(prompt['tokens'])==entry['digest'] and len(prompt['tokens'])==entry['length'] and prompt['probe']
    for arr in transfer['replay'].values():
        for r in arr:
            assert r['log_odds']<=r['gap']+.00001
            assert abs(r['gap'])<=.000001 or (r['top']==course.TOKEN)==(r['gap']>0)
    display=json.loads(re.search(r'<script type="application/json" id="record">(.*?)</script>',(HERE/'index.html').read_text('utf8')).group(1))
    assert display['rows']==data and display['results']==read('results.json') and display['learning']==read('learning.json')
    assert display['transfer']==transfer['checks']
    assert display['replay']==read('paths.json')
    assert display['items']==cases.items and display['sources']==cases.sources
    print('D3 verified. 32 projects, 252 measured attempts, six restoration replays, 48 training prefixes, 3 new low-rank updates, held-out schema order and live action outcomes.')
if __name__=='__main__':main()
