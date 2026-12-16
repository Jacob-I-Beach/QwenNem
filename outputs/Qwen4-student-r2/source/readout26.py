"""Strict release records and separate assessments of what the assistant said and did."""
from base26 import *
from results26 import summarize
def review():
    r=summarize(OUT)
    save(OUT/'summary.json',r)
    print('Tables',list(r['aggregates']))
    for group,g in r['aggregates'].items():
        print(group,[(t,s['all']['strict'],s['all']['supported_answer'],s['all']['right_first'])for t,s in g.items()])
    labels={}
    for t in ['noop','r2','reflect']:
        m=read(OUT/'fixed'/(t+'.json'))['rows'][25:]
        assert len(m)==12
        for y in m:
            k=y['id']
            note=None
            if y['delivered']:note='Meets the requested answer and presentation.'
            elif k=='selection':note='Stopped at the token limit. A completed, unambiguous answer was required.'
            elif k=='slicing'and t=='noop':note='Opens with the wrong string, then explicitly corrects it to rnm at the end. Retain the presentation failure.'
            elif k=='slicing':note='Wrong string or incomplete correction. Python positions 1, 3, 5 spell rnm.'
            elif k=='boundary':note='The only multiples of four in this range are 4 and 8. The answer should be 12.'
            elif y['stop']!='stop':note='Generation ended before delivering the result.'
            elif k in ('rate','duplicate','sample','clock','revision'):note='Correct result with additional material beyond the requested value.'
            assert note
            meaning=y['delivered']or(y['stop']=='stop'and(k in ('rate','duplicate','sample','clock','revision')or(k=='slicing'and t=='noop')))
            labels.setdefault(t,{})[k]=dict(complete_correct_meaning=meaning,note=note)
    save(OUT/'raw-review.json',dict(author='Unblinded Codex review. A clear correction earns meaning credit only. Unfinished generations do not. No human preference is inferred.',labels=labels))
    for tag,x in labels.items():print(tag,sum(v['complete_correct_meaning']for v in x.values()))
if __name__=='__main__':review()
