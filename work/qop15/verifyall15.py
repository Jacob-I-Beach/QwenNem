"""Verify with python -B -S -X utf8 work/qop15/verifyall15.py. No model or network."""
from paths15 import *
import assemble15,adapter15,analysis15,ground15,interaction15 as ix,nativecheck15,receipts15,steering15,verify15,panel15
def verify():
    if not __debug__:raise RuntimeError('Checks require assertions enabled')
    if (ROOT/'hashes.json').exists():
        for name,h in read(ROOT/'hashes.json').items():
            p=(ROOT/name).resolve()
            assert p.is_relative_to(ROOT.resolve())and sha(p)==h,name
    plan=read(OUT/'plan.json')
    assert all(sha(H/name)==v for name,v in plan['scripts'].items())
    checks=[('breadth-plan','program','breadth15.py'),('repair-plan','script','repair15.py'),('repair-plan','patch','bridge15.py'),
            ('interaction-plan','script','interaction15.py'),('native-plan','script','native15.py'),('native-plan','hook','hook15.py'),
            ('native-review-plan','score','nativegrade15.py'),('observer-amendment','source','receipts15.py'),
            ('choices-plan','source','choices15.py'),('choices-plan','guidance','authority15.py')]
    for planname,key,source in checks:assert read(OUT/(planname+'.json'))[key]==sha(H/source)
    identity=read(OUT/'identity.json')
    assert identity['shards']==read(OUT/'lineage-reference.json')['shards']
    assert identity['settings']['runtime']==plan['server']
    assert not identity['settings']['adapter_flag']
    assert adapter15.smoke_test(H/'fixtures-discovery',ix.LIGHT)
    counts=[verify15.verify_group(x)for x in ('discovery','breadth','repair','interaction')]
    assert [sum(x)for x in zip(*counts)]==[231,540]
    assert analysis15.review()==read(OUT/'review.json')
    for key in ('native','choices'):
        d=read(OUT/(key+'-runs.json'));p=read(OUT/(key+'-plan.json'))
        assert set(p['order'])==set(d)
        for k,v in d.items():
            assert v['live'] and v['ticket']==k and not v['errors']and not v['game']
            item=p['bank'if key=='native'else'prompts'][k[:2]]
            assert v['initial']=={k:digest(s.encode()) for k,s in item['files'].items()},k
            assert len(v['events'])==1 and v['events'][0]['engine_events']==len(v['events'][0]['calls'])
            if k.startswith('45'):
                x=v['events'][0]['new_file']
                assert digest(x.encode())==v['after']['approved.txt'] and x.strip()=='12x16'
        result=receipts15.proof(d)if key=='native'else nativecheck15.choice_results(d)
        assert read(OUT/(key+'-results.json'))==result
    assert steering15.develop()==read(OUT/'teaching.json')
    assert assemble15.native()==read(OUT/'native-view.json')
    assert panel15.render()==(OUT/'explorer.html').read_bytes()
    assert assemble15.csvdata(panel15.page_data()['pages'])==(OUT/'summary.csv').read_bytes()
    assert read(OUT/'dashboard-check.json')['hash']==sha(OUT/'explorer.html')
    assert read(OUT/'dashboard-check.json')['responses']==514
    print('17 native sessions and all role, scope, prompt, action, outcome and viewer checks passed.')
if __name__=='__main__':verify()
