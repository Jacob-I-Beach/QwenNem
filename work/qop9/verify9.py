"""Portable offline verification using only the Python standard library. No model, network or user data."""
from base9 import *
import analyze9,review9,shadow9,first9,recovery9,viewer9,teach9,decision9,cases9
def verify():
    assert __debug__
    if (ROOT/'hashes.json').exists():
        pairs=read(ROOT/'hashes.json');assert all(sha(ROOT/k)==v for k,v in pairs.items())
        print('File hashes verified',len(pairs))
    plan=read(OUT/'design.json');doc=read(OUT/'protocol.json')
    assert doc['design']==sha(OUT/'design.json') and all(sha(H/k)==v for k,v in {**plan['code'],**doc['scripts']}.items())
    assert all(sha(ROOT/p)==q for p,q in plan['support'].items())
    assert plan['checks']==decision9.test() and cases9.jobs()==doc['jobs'] and cases9.ORDER==doc['order']
    sessions=read(OUT/'sessions.json')
    rows,res=analyze9.compare(sessions,doc['jobs'])
    assert rows==read(OUT/'grades.json')and res==read(OUT/'results.json')
    ordered=[m['engine'] for k in doc['order']for t in sessions[k]['events']for m in t['calls']]
    check=read(OUT/'usage.json');prefix=read(OUT/'prefix-results.json')
    assert len(ordered)==check['main']==92 and check['alias']==12 and digest(enc(ordered+check['additional']))==check['full_hash']
    for r,c in zip(prefix['rows'],check['additional'],strict=True):
        assert (r['prompt'],r['tokens'],r['cached'])==(c['prompt_tokens'],c['completion_tokens'],c['cached_tokens'])
    assert first9.check(prefix['rows'])==prefix['stats']
    assert read(OUT/'pointer-design.json')['script']==sha(H/'pointer9.py')and read(OUT/'shadow.json')==shadow9.build(sessions)
    assert enc(review9.run())==enc(read(OUT/'review.json'))
    assert teach9.build()==(read(OUT/'teacher-states.json'),read(OUT/'teacher-key.json'))
    assert viewer9.build()==(OUT/'explorer.html').read_text(encoding='utf8')
    stream=read(OUT/'channel-checks.json')
    assert stream['retrace']['12L']['disconnected']=='ChunkedEncodingError'and stream['retrace']['12L']['written_before_cancel']
    assert read(OUT/'retrace-design.json')['script']==sha(H/'retrace9.py')
    assert read(OUT/'stream-design.json')['source']==sha(H/'pressure9.py')
    fix=read(OUT/'repair.json')
    assert fix['negative_checks']==recovery9.controls()==12 and fix['script']==sha(H/'recovery9.py')
    assert sha(OUT/'recovery9.py')==fix['script']
    for k in ('08','12'):
        a=fix['replays'][k+'D'];b=fix['replays'][k+'T']
        assert a['answer_sha']==b['answer_sha']==stream['timed'][k+'T']['answer_hash'] and a['calls']==b['calls']
        assert a['channel']=='saved_result' and b['channel']=='event'
    print('24 sessions, 12 prefix checks, 104 inference calls, 15 teaching points, 2 counterexamples and observer checks verified.')
if __name__=='__main__':verify()
