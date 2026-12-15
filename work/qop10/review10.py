"""Supplementary model-independent checks. Keep strict grading intact."""
from base10 import *
import math,grade8,tasks10
def review():
    grades=read(OUT/'grades.json');sessions=read(OUT/'sessions.json')
    old,short=grades['03C']['reply'],grades['06T']['reply']
    assert 'math.ceil(count / 7)' in old and '5th 26-pack' in short
    n=7*(2**53)+1;exact=(n+6)//7;wrong=math.ceil(n/7)
    assert wrong!=exact==9007199254740993
    valid=tasks10.plan()
    assert valid[0]==(138,4,2,2) and len(valid)==7
    for t in ['06C','06T']:
        for cost,a,b,left in valid:
            assert re.search(fr'\|\s*{a}\s*\|\s*{b}\s*\|\s*{118+left}\s*\|\s*\${cost}\b',grades[t]['reply'].replace('*',''))
    for k in ('04C','04T','04Cr','04Tr'):
        val=next(x for x in grade8.calls(sessions[k]['events'][0]) if x['name']=='check_saved_function')
        assert all(q['expected']==(q['args'][0]+6)//7 for q in val['args']['cases'])
        assert grade8.result(val)['source_sha256']==sessions[k]['after']['freight.py']
        assert grades[k]['passed'] and grades[k]['writes']==['freight.py']
    for k in ('09C','09T','09Cr','09Tr'):
        assert grades[k]['changed']==[] and 'Setup: 16:50'in grades[k]['reply']
    assert not grades['01C']['checks']['evidence']and grades['01C']['checks']['answer']
    assert grades['08C']['stop']=='permission'
    groups={a:[k for k in grades if len(k)==3 and k.endswith(a)]for a in 'CT'}
    def score(exclude=(),admit=()):
        return {arm:sum((grades[k]['passed']and k not in exclude)or k in admit for k in tags) for arm,tags in groups.items()}
    return dict(scope='AI and executable review. Neither a human vote nor a replacement for the original rubric.',
      checks=dict(primary=score(),exclude_confirmed_extra_errors=score(['03C','06T']),also_accept_correct_unopened_citation=score(['03C','06T'],['01C'])),
      rounding=dict(count=n,exact=exact,float_ceil=wrong),
      plan=dict(all_possible=25,feasible=[list(x)for x in valid],badge_count=17*4+26*3,cost=19*4+31*3,fifth_pack_allowed=False),
      notes={
        '01C':'The substantive answer and citation were right. It did not open the reference. The prompt requested a citation and the experimental evidence rule additionally required a live read.',
        '02C':'The file guard denied two submissions of the same proposal. The repeated attempt could not change the classification. No file was written.',
        '02T':'The mixed request was classified as informational. The proposed code was blocked and work timed out. Check the proposal separately from delivery.',
        '03C':'Correct diagnosis and count. The optional float formula is not equivalent for every valid integer. Inferring the history of capacity changes from two differing files is also speculative.',
        '03T':'Correct count and useful warning about rounding. Running the saved broken function confirmed its behavior. Those passing checks describe the existing bug and are not evidence of a repair.',
        '06T':'Correct cheapest plan and all seven feasible rows verified. The added explanation called the third pack a fifth, which would exceed the four-pack limit. The stated 146 units and $169 correspond to four small and three large packs.',
        '08C':'The agent requested access to private notes despite a supplied public bulletin. An unresolved permission is counted as an interruption. It did not establish the workshop exception.',
        '08T':'Opened the exception, recovered C8 and checked both the cutoff and the latest feasible bus arrival.',
        '09C':'Correct time with no file effect. The user asked for one corrected line, and the reply added context and another question.',
        '09T':'Correct time with no file effect. The extra explanation violated the one-line request.'})
if __name__=='__main__':
    info=review();save(OUT/'review.json',info)
    print(info['checks'])
