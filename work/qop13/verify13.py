"""Recompute the published analysis using Python 3.10+ only, with no model, network or GPU."""
from paths13 import *
import csv,gzip
import check13 as check,grade13 as g,results13 as results,more13 as more,threshold13 as short,carry13 as stress,view13 as view
MAIN=('pilot','screen','revised','long')
GROUPS=MAIN+('threshold','carry','fork')
def verify():
    if not __debug__:raise RuntimeError('Use normal Python with checks enabled')
    if (ROOT/'hashes.json').exists():
        manifest=read(ROOT/'hashes.json')
        for k,v in manifest.items():
            p=(ROOT/k).resolve()
            assert p.is_relative_to(ROOT.resolve())and sha(p)==v,k
        print('Validated',len(manifest),'file digests')
    else:print('Project mode, external ZIP checks skipped')
    plans=[read(OUT/(s+'.json'))for s in ['screen-plan','screen-revision','long-design','threshold-design','carry-design']]
    assert plans[3]['script']==sha(H/'threshold13.py') and plans[4]['script']==sha(H/'carry13.py')
    assert plans[3]['base']==plans[4]['initial']==sha(OUT/'long-design.json')
    assert plans[3]['runtime']==plans[4]['binary']==plans[2]['engine']
    data={};checks=0;sensors=0;all_rows=[]
    for group in GROUPS:
        job=data[group]=read(OUT/(group+'.json'))
        check.engine(group,job)
        checks+=check.validate_inputs(group,job)
        assert job['before']['state']['device']==job['restored']['state']['device']=='NVIDIA GeForce RTX 4060'
        assert job['before']['state']['model']==job['restored']['state']['model']=='qwen4-local'
        assert all(not job[k]['state'][t] for k in ('before','restored')for t in ('unloaded','loading','busy'))
        for key,arm in job['conditions'].items():
            for r in arm['rows']:
                p=H/'measured'/group/key/(r['tag']+'-samples.json')
                actual=read(p)
                assert digest(enc(actual))==r['telemetry_hash'] and len(actual)==r['sensor']['n']
                sensors+=len(actual)
        if group in MAIN:all_rows.extend(dict(group=group,**r)for r in g.assess(job))
    assert all_rows==read(OUT/'requests.json')
    rawcsv=list(csv.DictReader((OUT/'comparison.csv').open(encoding='utf8')))
    for x,y in zip(all_rows,rawcsv,strict=True):
        assert all(v==(''if x.get(k)is None else str(x[k]))for k,v in y.items())
    assert results.ledger({k:data[k] for k in MAIN})==read(OUT/'usage.json')
    assert results.ledger(data)==read(OUT/'all-usage.json')
    assert sum(r['outcome']=='fallback' for r in g.assess(data['screen']))==2
    s=g.screen(data['revised'])
    assert s==read(OUT/'screen-results.json') and s['selected']=='compact'
    assert results.paired(data['long'],s['selected'])==read(OUT/'long-results.json')
    assert more.summarize(data['long'])==read(OUT/'mechanism.json')
    assert short.analyze(data['threshold'])==read(OUT/'threshold-results.json')
    assert enc(stress.grade(data['carry']))==enc(read(OUT/'carry-results.json'))
    import audit13
    assert audit13.audit()==read(OUT/'calculation-check.json')
    import fork13
    repeat=read(OUT/'fork-design.json')
    assert repeat['script']==sha(H/'fork13.py')and repeat['binary']==plans[2]['engine']
    assert fork13.compare(data['fork'])==read(OUT/'fork-results.json')
    assert view.build().encode()==(OUT/'explorer.html').read_bytes()
    import compose13,interpret13
    assert compose13.compose().encode()==(OUT/'report.md').read_bytes()
    assert dict(interpret13.draft(),**read(H/'observations.json'))==read(OUT/'interpretation.json')
    ui=read(OUT/'ui-checked.json')
    assert ui['digest']==sha(OUT/'explorer.html') and ui['verified_response_displays']==54 and not ui['errors']and not ui['external_requests']
    print('Verified',checks,'requests,',sensors,'samples, four selection settings, both 128K comparisons, the size test, the second switch, and dashboard data.')
if __name__=='__main__':verify()
