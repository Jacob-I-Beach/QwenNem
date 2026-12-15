"""Separate live opinions from the primary scoring key and resume the unpublished cases."""
from base11 import *
import reader11
def prepare():
    original=reader11.judge
    def if_key(item,reply):
        if item.get('target')=='withheld':return dict(usage_note='Independent opinion only. No scoring key supplied.')
        return original(item,reply)
    reader11.judge=if_key
    assert reader11.judge(dict(target='withheld'),'VALUE 1')['usage_note']
    assert reader11.judge(dict(target='withheld'),'ASK')['usage_note']
    assert reader11.judge(dict(target='test',program_returned=1,test_expected=2),'VALUE 1')['right']
    frozen(OUT/'transfer-resume.json',dict(script=sha(H/'continue11.py'),prior=sha(OUT/'incomplete-reader.json'),saved={k:sha(H/'transfer'/(k+'.json'))for k in ['12P','12E','13E']},limits='Collection patch only. Prior 13E retained. 13P resubmitted after one unscored reading on a fresh temporary path. Treat that path pair as unmatched. No prior project scores overwritten.'))
if __name__=='__main__':
    prepare()
    if sys.argv[1]=='transfer':
        import transfer11 as t,fresh11 as f
        assert t.design() and f.lock()
        t.launch(True)
    elif sys.argv[1]=='student':
        import student11 as s
        assert s.lock()
        s.run()
    elif sys.argv[1]=='hold':
        import hold_driver11 as h
        assert h.design()
        h.run(True)
