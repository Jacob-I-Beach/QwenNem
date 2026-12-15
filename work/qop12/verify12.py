"""Offline analysis from the measurements. No student code or CUDA execution."""
from base12 import *
import aggregate12 as a,jobs12 as j,choice12,teaching12,explore12,grade8,publish12,summarize12,timeline12
def verify():
    if not __debug__:raise RuntimeError('Enable Python assertions')
    if (ROOT/'hashes.json').is_file():
        items=read(ROOT/'hashes.json')
        assert all(sha(ROOT/q)==v for q,v in items.items())
        print('Archive entries checked',len(items))
    protocol=read(OUT/'protocol.json')
    assert sha(OUT/'design.json')==protocol['prior'] and read(OUT/'design.json')['selector']==sha(H/'choice12.py')
    assert all(sha(ROOT/n)==value for n,value in protocol['sources'].items())
    assert protocol['runner']==sha(H/'runner12.py')and protocol['scorer']==sha(H/'assess12.py')
    assert sha(H/'graded12.py')==read(OUT/'scorer-receipt.json')['corrected']
    assert (H/'graded12.py').read_text()==(H/'assess12.py').read_text().replace("job['item']['topic']","job['topic']")
    assert j.cases()==protocol['jobs']and {k:j.hidden(k)for k in j.cases()}==protocol['hidden']
    runs=read(OUT/'sessions.json');opinions=read(OUT/'readings.json');proof=read(OUT/'verification.json')
    for k,v in opinions.items():
        item=json.loads(v['q']['messages'][-1]['content'])
        assert set(item)=={'arguments','specification','function'}and item['specification']==protocol['jobs'][k]['item']['files']['SPEC.md']
        assert digest(json.dumps(v['q'],ensure_ascii=False,separators=(',',':')).encode())==v['call']['sha256']
    rows,summary=a.analyze(runs,proof,opinions,True)
    assert rows==read(OUT/'grades.json')and summary==read(OUT/'results.json')and len(rows)==20
    for k,r in runs.items():
        assert all(digest(t.encode())==r['after'][n]or digest(t.replace('\n','\r\n').encode())==r['after'][n] for n,t in r['files'].items())
        for label,v in proof[k].items():
            if v['passed']:assert v['cases']and all(z['passed']for z in v['cases'])
    seq=[c['engine']for tag in read(OUT/'order.json')for v in runs[tag]['events']for c in v['calls']]
    data=read(OUT/'usage.json')
    assert digest(enc(data['reader']+seq))==data['sha']
    assert teaching12.build(rows,runs)==(read(OUT/'teaching-states.json'),read(OUT/'teaching-key.json'))
    configs,x,t,z=[read(OUT/(f+'.json'))for f in ['gpu-configs','gpu-requests','gpu-activity','gpu-stages']]
    assert publish12.compute(configs,x,t,z)==read(OUT/'gpu-findings.json')
    assert summarize12.tabulate(configs,x)==read(OUT/'gpu-summary.json')
    bp=read(OUT/'backend-design.json')
    assert all(sha(H/f)==v for f,v in bp['source'].items())
    assert sha(H/'gpu_trace2.cpp')==read(OUT/'follow-design.json')['source']
    assert sha(H/'timeline12.py')==read(OUT/'follow-design.json')['timeline']
    assert sha(H/'preparation12.py')==read(OUT/'input-revision.json')['source']
    assert sha(H/'last12.py')==read(OUT/'long-trace-design.json')['script']
    assert sha(H/'workerhost12.py')==read(OUT/'worker-design.json')['host']
    assert all(m['engine']==bp['runtime']==protocol['engine'] for m in configs.values())
    stats=read(OUT/'gpu-sensors.json');ledger=read(OUT/'gpu-ledgers.json')
    for q in x:
        assert q['sample_digest']==digest(enc(stats[q['variant']][q['tag']]))
        y=ledger[q['variant']][q['index']-1]
        assert y['completion_tokens']==q['output_count']and y['prompt_tokens']==q['prompt_tokens']
        assert y['cached_tokens']==q['cache']
        if q['marks']:
            assert q['marks']['end']['dropped']==q['marks']['end']['bad']==0
            report=t[q['variant']+'/'+q['tag']]
            assert report['all']['n']<=q['marks']['end']['records']
            assert abs(report['copies_only_ms']+report['kernels']['union_ms']-report['all']['union_ms'])<.001
    assert all(v[1]['state']['ctx']==135168 and not v[1]['state']['unloaded'] for v in read(OUT/'gpu-lifecycle.json')['service'].values())
    assert explore12.render().encode()==(OUT/'explorer.html').read_bytes()
    print('Verified',len(runs),'agent sessions and',data['n'],'model calls,',len(x),'benchmark requests,',len(t),'traces, verification and dashboard.')
def gpu_raw(folder):
    expected=read(OUT/'gpu-activity.json')
    for row in read(OUT/'gpu-requests.json'):
        if not row['marks']:continue
        label=row['variant']+'/'+row['tag']
        assert timeline12.parse(Path(folder)/row['variant'],row)==expected[label],label
    print('Recomputed all raw trace interval unions.')
if __name__=='__main__':
    verify()
    if len(sys.argv)>1:gpu_raw(sys.argv[1])
