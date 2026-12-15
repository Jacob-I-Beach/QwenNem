"""Populate the optional progress display when no answer key was supplied. The first new 13P response is already saved and must be reused."""
from base11 import *
import continue11,reader11
def run(which):
    continue11.prepare()
    old=reader11.judge
    def render(case,answer):
        data=old(case,answer)
        if case['target']=='withheld':data.update(side='ungraded',right=None)
        return data
    reader11.judge=render
    sample=render(dict(target='withheld'),'VALUE 42')
    assert 'side'in sample and sample['right']is None
    frozen(OUT/'advisory-log.json',dict(source=sha(H/'advisory11.py'),repair=sha(OUT/'transfer-resume.json'),retained=sha(H/'reference/13P.json'),method='The progress print following the second reading assumed a grade and exited after saving the response. Reuse this saved 13P answer without a third generation. Display only ungraded for new independent opinions. No user request for 13P had been submitted.'))
    if which=='transfer':
        import transfer11 as t,fresh11 as f
        assert t.design()and f.lock()
        t.launch(True)
    elif which=='student':
        import student11 as s
        assert s.lock()
        s.run()
    elif which=='hold':
        import hold_driver11 as h
        assert h.design()
        h.run(True)
if __name__=='__main__':run(sys.argv[1])
