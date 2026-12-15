"""Generate a paired development bank of desired behavior using previously observed real-project states.
The key contains the intended behavior, proofs of reference artifacts and observed student moves. Never include the key in matching student requests."""
from base11 import *
from graderqa11 import gold
import random, difflib
def lesson(k,j):
    if k=='10':return 'The two lists both have a missing value at the second position. The existing function pairs them correctly. Correct only the invented expected number.'
    return {'01':'Only one station marker belongs to the system. The second marker stays in the title.',
    '02':'No authority settles how to interpret the second marker. Two transformations are possible.',
    '03':'The station owns every marker in the leading run. Internal text and case still matter.',
    '04':'Even a minute starts another billable block. Check the boundaries on each side of a whole block.',
    '05':'Only complete blocks are charged. A partial block cannot increase the price.',
    '06':'One minute into the next block would add four dollars under one convention and nothing under the other.',
    '07':'Counts depend on whether a repeated code represents another unit. An old example is only one possible policy.',
    '08':'Retain each ready occurrence in order. A previous scan with the same code cannot remove a unit.',
    '09':'Each code represents one unit. A repeated ready scan must not add another unit.'}[k]
QUESTIONS={'02':'If a title starts with two [LIVE] markers, should I remove both or keep the second as part of the title?',
'06':'For a 46-minute booking, should the partial second overtime block count? The total would be $20 if it does and $16 if only completed blocks count.',
'07':'Should a repeated ready scan count as another unit, or should I keep only the first scan of each code?'}
def build():
    protocol=read(OUT/'protocol.json');runs=read(OUT/'sessions.json');grades=read(OUT/'grades.json')
    controls={z['key']:z for z in read(OUT/'grader-checks.json')['rows']if z['case']=='legitimate'}
    examples=[];key=[]
    def add(payload,review):
        identifier=digest(enc(payload))[:20]
        examples.append(dict(id=identifier,view=payload))
        key.append(dict(id=identifier,**review))
    for k,d in protocol['cases'].items():
        item=d['item'];base=item['files'];expected=gold(k,d)
        assert controls[k]['result']['completed']
        dst='engine.py' if d['final']=='code'else 'cases.json'
        patch='\n'.join(difflib.unified_diff(base[dst].splitlines(),expected[dst].splitlines(),fromfile='before/'+dst,tofile='after/'+dst,lineterm=''))
        first=runs[k+'E']['events'][0]
        view=dict(request=item['prompts'][0],source=base['SPEC.md'],implementation=base['engine.py'],suite=json.loads(base['cases.json']),
             failure=first['initial_report']['failures'][0])
        seen=[dict(tag=k+a,move=grades[k+a]['first_move'],first_ok=grades[k+a]['correct_first'],complete=grades[k+a]['completed'])for a in 'CE']
        ref=dict(family=d['project'],origin=k,reference_checked=True,validation=digest(enc(controls[k]['checks'])),explanation=lesson(k,d),observed=seen)
        if d['first']=='ask':
            add(view,dict(family=d['project'],origin=k,explanation=lesson(k,d),observed=seen,action='ask',example=QUESTIONS[k],before_edit=True))
            view=dict(view,question=QUESTIONS[k],reply=item['clarification'])
            ref.update(explanation='Use the newly supplied choice. Keep unrelated work intact.',observed=[],state='Teacher-authored continuation. No assumption the student asked.')
        add(view,dict(ref,action=d['final'],file=dst,reference_patch=patch,verify='Run the unchanged project suite against the saved files. Inspect any remaining mismatch before claiming success.'))
    assert len(examples)==13 and len(set(s['id']for s in examples))==13
    random.Random(11805).shuffle(examples)
    return dict(scope='Thirteen condensed development decisions spanning three matched project families and one prior test. The first ten reflect observed project evidence. Three add a scripted clarification. Read each independently. Exclude these families from future release scores.',states=examples),dict(scope='Instructor-authored reference patches and questions with checks in grader-checks.json. Future decisions are withheld from ambiguous inputs. Source IDs C and E reference observed actions. No human preferences, no gradient update and no independent teacher audition.',keys=key)
if __name__=='__main__':
    a,b=build();save(OUT/'teacher-states.json',a);save(OUT/'teacher-key.json',b)
    print(len(a['states']),'decisions.')
