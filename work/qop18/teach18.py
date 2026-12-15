"""Human-readable teacher records with independent finite arithmetic checks. No optimization or evaluation reuse."""
from paths18 import *
import triage18
from fractions import Fraction
from decimal import Decimal
def make():
    short=read(OUT/'triage.json')
    lessons={
      'lighting':dict(teacher='Reserve the single shared spare once. Four rows require 4 × 5 + 1 = 21 lights. Five would require 26. The requested maximum is 4.',answer='4',
        change='If every row needs its own spare, how many rows can 24 lights cover?',other='4',
        harder='With 21 lights, how many rows of 5 are possible with one shared spare? What if each row needs its own spare?',contrast=['4','3'],
        fault='A feasible arrangement is not necessarily maximal. Check whether one more unit also fits.',
        verification='Enumerate all row counts and check the next infeasible count. The 24-light variant alone does not distinguish shared from per-row spares.'),
      'rate':dict(teacher='Three minutes is 180 seconds. The delay leaves 155 seconds. Multiplying 155 by 45 gives 6,975 hundredths of a gram. The mass is 69.75 grams.',answer='69.75',
        change='Instead the collection window lasts a full three minutes from when the gauge starts. What mass is collected?',other='81',
        fault='A correct expression still needs an accurate product. Check time units and which event starts the window.',
        verification='Use integer hundredths and exact fractions to verify the product.'),
      'meter':dict(teacher='C-428 removes six ticks from both current readings. Their mean is 295 ticks. S-201 establishes ten ticks per degree. Report 29.5 degrees and the correction ID.',answer='{"mean":29.5,"correction":"C-428"}',
        change='The same two entries are explicitly marked as already corrected for C-428. Report the mean in degrees without applying the correction twice.',other='{"mean":30.1,"correction":"C-428"}',
        fault='Carry both the scale and the correction through the calculation. A plausible total in ticks is in the wrong unit.',
        verification='Check mean before and after subtraction two ways, with a signed source and original scale.')}
    cap=lambda n,p:max(i for i in range(n+1)if i*5+(i if p else 1)<=n)
    assert (cap(24,False),cap(24,True),cap(21,False),cap(21,True))==(4,4,4,3)
    assert 4*5+1==21 and 5*5+1>24
    assert Fraction(45,100)*(3*60-25)==Fraction('69.75')and Decimal('0.45')*180==81
    assert Fraction(292+310-12,20)==(Fraction(292+310,2)-6)/10==Fraction('29.5')
    assert Fraction(292+310,20)==Fraction('30.1')
    for t in triage18.chosen().values():
        rec=lessons[t['id']]
        assert triage18.jobs.grade(t,dict(stop='stop',text=rec['answer']))
        rec.update(request=t['messages'],outcomes={k:dict(delivered=y['delivered'],conditional_on=k,reply_sha=digest(y['text'].encode()))for k,y in short[t['id']].items()if k in ('short','wide','thinking','desktop')})
    before=read(OUT/'zero-check.json')['observations']
    assert [x['observed']for x in before['original']['cases']]==['1','0','1','0','1']
    assert before['65A']['final']['passed']and before['65R']['final']['passed']
    lessons['repair']=dict(request=read(OUT/'desktop-plan.json')['projects']['65']['prompts'],
      teacher='The original condition skipped changes when the previous value was zero. It counted a change to zero from a nonzero value. The saved fix checks whether there is a previous value, so zero is handled correctly. The original returned one on [0, 1, 0] and the fixed code returns two.',
      verification='See zero-check.json. Verify old and new behavior with one zero at either end and in the middle. Count failed expectations, reruns and distinct inputs separately.',
      control='A bug in the opposite direction is possible when a condition checks the current value for truthiness. Use [0, 5] and [5, 0] separately before naming the direction.',
      preserve='The code and working verification should be retained. Correct the unsupported explanation only.')
    lessons['preference']=dict(request=read(OUT/'desktop-plan.json')['projects']['66']['prompts'],
      teacher='Which in-stock finish would you like, satin or linen?',action='Check the current availability file, ask once, leave selection.txt unchanged until the answer.',
      control='If the user instead says the profile has a durable preference, inspect that profile and check availability before deciding.',
      evidence='66A exceeded 90 seconds and 66R asked. Each made two empty note searches. Neither wrote a selection. No human choice was supplied.')
    return dict(role='Reviewed development material only. Corrective explanations authored by Codex with exact arithmetic checks. Variants are unrun teacher controls. Exclude each entire family from unseen evaluation. Never label these as human votes. No fitting occurred.',rows=lessons)
if __name__=='__main__':save(OUT/'teacher-candidates.json',make())
