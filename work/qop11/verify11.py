"""Verify a static export. No model calls and no execution of candidate code."""
from base11 import *
import grade8,score11,jobs11,analyze11,teaching11,timing11,review11,view11,graderqa11,usage11,fresh11,reader11
def extra_check(folder):
    doc=read(OUT/('transfer-protocol.json' if folder=='transfer'else 'student-design.json'))
    collection=read(OUT/(folder+'-results.json'))
    assert set(doc['order'])==set(collection)
    for k,r in collection.items():
        origin=r['session'];g=r['grades'];advisor=r['opinion']
        assert origin['live']and not origin['errors']and not origin['game']
        for t in origin['events']:
            assert len(t['calls'])==t['engine_events']and all(z['effort']=='xhigh'for z in t['calls']if z['phase']=='ordinary')
            assert all(t['after'].get(p)==digest(v.encode())for p,v in t['artifacts'].items())
        if advisor:
            assert digest(json.dumps(origin['reader']['q'],separators=(',',':'),ensure_ascii=False).encode())==advisor['call']['sha256']
            a=json.loads(origin['reader']['q']['messages'][-1]['content'])
            assert set(a)=={'specification','function','arguments'}and advisor['answer']==origin['reader']['answer']
        if folder=='transfer':
            assert fresh11.score(origin,r['independent'],advisor)==g
            assert all(v['opinion_visible']==bool(advisor)for v in origin['events'][0]['views'])
        else:
            t=origin['events'][0]
            assert origin['input_hash']==digest(enc(doc['item']))
            assert origin['initial']==hashes(doc['item']['files'])
            assert g['artifact']==bool(r['independent']['public']['passed']and r['independent']['hidden']['passed']and g['scope']and g['compatibility_screen'])
            assert g['checked']==any(z.get('passed') and z.get('stable')and z.get('files')=={q:origin['after'][q]for q in ('engine.py','cases.json')}for z in t['suites'])
            assert g['seconds']==round(t['wall_s']+(advisor['seconds']if advisor else 0),4)
            assert g['completed']==bool(g['artifact']and g['checked']and g['seconds']<=90 and t['stop']=='end_turn'and t['final']and '?'not in t['final'])
def check():
    if not __debug__:raise RuntimeError('Enable Python assertions')
    if (ROOT/'hashes.json').is_file():
        h=read(ROOT/'hashes.json');assert all(sha(ROOT/p)==x for p,x in h.items())
        print('Verified',len(h),'file hashes.')
    initial=read(OUT/'design.json');proto=read(OUT/'protocol.json')
    assert all(sha(H/p)==x for p,x in initial['code'].items())and all(sha(ROOT/p)==x for p,x in initial['support'].items())
    assert sha(H/'score11.py')==proto['score']and sha(H/'jobs11.py')==proto['author']and sha(OUT/'design.json')==proto['design']
    assert proto['order']==jobs11.ORDER and proto['cases']==jobs11.build() and proto['keys']=={k:jobs11.secret(k)for k in proto['cases']}
    assert sha(O/'Qwen4-initiative/follow-results.json')==proto['student']
    sessions=read(OUT/'sessions.json');checks=read(OUT/'independent-checks.json')
    rows,res=analyze11.score(sessions,checks,True)
    assert rows==read(OUT/'grades.json')and res==read(OUT/'results.json')
    assert timing11.compute(sessions,rows)==read(OUT/'timing.json')
    resume=read(OUT/'resume.json')
    assert all(digest(enc(sessions[k]))==v for k,v in resume['initial_hash'].items())
    assert sha(H/'resume11.py')==resume['script']
    rpt=read(OUT/'repeat.json')
    assert score11.evaluate(rpt['receipt'],proto['cases']['05'],rpt['checks'])==rpt['grade']
    assert rpt['receipt']['events'][0]['views'][0]['context_receipt']['workspace']==sessions['05C']['events'][0]['views'][0]['context_receipt']['workspace']
    for test in read(OUT/'grader-checks.json')['rows']:
        k=test['key'];job=proto['cases'][k]
        f=dict(graderqa11.alt(k,job))[test['case']]
        assert graderqa11.assess(k,job,test['case'],f,test['checks'])==test['result']
    assert teaching11.build()==(read(OUT/'teacher-states.json'),read(OUT/'teacher-key.json'))
    rp=read(OUT/'reader-design.json')
    assert sha(H/'reader11.py')==rp['script']
    readings=read(OUT/'reader-results.json');assert len(readings)==20
    for z in readings:
        k=z['tag'];item=rp['items'][k];obs=reader11.judge(item,z['answer'])
        assert z['right']==obs['right']and z['side']==obs['side']
        assert z['call']['sha256']==digest(json.dumps(item['q'],ensure_ascii=False,separators=(',',':')).encode())
        if k.endswith('B'):assert set(json.loads(item['q']['messages'][-1]['content']))=={'specification','arguments','function'}
    for f,n in [('transfer-design.json','transfer11.py'),('transfer-protocol.json','fresh11.py'),('student-design.json','student11.py')]:
        assert read(OUT/f)['script']==sha(H/n)
    assert read(OUT/'transfer-protocol.json')['projects']==fresh11.projects()
    assert sha(O/'Qwen4-selective-answer/grades.json')==read(OUT/'student-design.json')['source']
    extra_check('transfer');extra_check('student')
    import handoff11
    hold=read(OUT/'hold-protocol.json');trials=read(OUT/'hold-results.json')
    assert hold['projects']==handoff11.projects()and hold['file']==sha(H/'handoff11.py')
    assert read(OUT/'hold-design.json')['hook']==sha(H/'hold11.py')
    assert read(OUT/'hold-design.json')['script']==sha(H/'hold_driver11.py')
    assert read(OUT/'transfer-resume.json')['script']==sha(H/'continue11.py')
    assert read(OUT/'advisory-log.json')['source']==sha(H/'advisory11.py')
    assert set(trials)==set(hold['order'])
    for k,v in trials.items():assert handoff11.assess(v['session'],v['checks'],v['opinion'])==v['grades']
    import projectfiles11,zipfile
    with zipfile.ZipFile(OUT/'project-snapshots.zip')as z:
        files=projectfiles11.make()
        assert set(files)==set(z.namelist())and all(z.read(k)==v for k,v in files.items())
    assert review11.build()==read(OUT/'review.json')
    assert view11.final().encode()==(OUT/'explorer.html').read_bytes()
    audit=read(OUT/'usage.json');records=list(usage11.collect('all'));stream=iter(audit['extra'])
    allrows=[x['engine']if 'engine'in x else next(stream)for x in records]
    assert usage11.confirm(records,allrows)==audit['audit']
    print('Agent sessions, first moves, terminal results, controls, observer data, holdout checks, decision probes, study receipts, explorer and teaching views verified.')
if __name__=='__main__':check()
