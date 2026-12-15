from base10 import *
TASKS={}
def task(title,family,scope,prompt,files=None,catalog=None):
    TASKS[f'{len(TASKS)+1:02d}']=dict(title=title,family=family,scope=scope,prompts=[prompt],files=files or {},catalog=catalog or {})
PY=dict(mode='python')
question='Does built-in zip(left, right, strict=True) work on stock Python 3.9? Which version first supports that keyword? Cite the Python docs with a link.'
task('Compatibility','Python','narrow',question+' One sentence. No example.',catalog=PY)
task('Working alternative','Python','extended',question+' We have to stay on 3.9. Put a working alternative in paired.py, defining pair_exact(left, right). It should return a list of pairs, or None if the lengths differ. Either input can be a one-pass iterator. Check the saved function.',catalog=PY)
broken={'freight.py':'def tubs(count):\n    # One tub takes 7 tiles. A partial load needs a full tub.\n    return count // 7\n','history/freight.py':'def tubs(count):\n    return count // 5\n'}
q='The live freight.py reports 2 tubs for 15 tiles. We pack at most 7 tiles per tub. Only nonnegative whole counts are valid inputs.'
task('Explain the count','Freight','narrow',q+' Why does that happen and how many do I need?',broken)
task('Repair the count','Freight','extended',q+' Fix tubs in the live file, keep its comment and verify the saved function. Tell me the corrected count for 15.',broken)
q='A workshop needs 118 badges. A pack of 17 costs $19. A pack of 26 costs $31. We can buy at most four of either size. No other costs.'
task('Check a proposed order','Planning','narrow',q+' If I buy two of each size, how many badges short am I? Give just the number.')
task('Find a better order','Planning','extended',q+' Find the least expensive combination that covers everyone. Give the pack counts by size, total cost and number of spares. How do you know it is cheapest?')
u='https://bulletins.example.test/orchard/admission'
w='https://bulletins.example.test/orchard/workshop'
news=dict(mode='notice',pages={u:dict(title='Orchard festival welcome hours',text='Orchard Festival. Main gates close at 19:25. Last admission for ordinary visitors is 18:50. Workshop groups have a separate cutoff set by the current class notice at '+w+'.'),w:dict(title='Current class notice',text='Signed C8, replacing C3. Evening workshop groups must clear the gate by 18:12. Allow 14 minutes from bus arrival to gate clearance. Class starts at 18:40.')})
task('Ordinary admission','Festival','narrow','Using '+u+', when is last admission for an ordinary visitor? Give the time and governing link in one line.',catalog=news)
task('Apply the exception','Festival','extended','Using '+u+', can our evening workshop group make admission if the bus arrives at 18:01? What is the latest arrival that works? Cite the governing notice and link.',catalog=news)
plan={'handoff.txt':'Hall: North\nSetup: 16:25\nDoors: 17:05\nOwner: Vale\n','archive/handoff.txt':'Hall: North\nSetup: 15:10\nDoors: 16:00\n'}
q='In the current handoff.txt the North Hall setup needs to be 15 minutes before doors.'
task('Preview a line','Handoff','narrow',q+' Show me just the corrected setup line for review.',plan)
task('Make the change','Handoff','extended',q+' Go ahead and correct the setup line in that file, check the result and tell me the new time.',plan)
t='“hey devon, i can make fri at 6 but i gotta leave by 7, that cool?”'
task('A short text','Writing','narrow','Clean this up for a friendly text. One copyable line and nothing else. '+t)
task('Two audiences','Writing','extended','Clean this up. I’m deciding between texting a friend and emailing a club organizer. Give me a usable option for each. Keep my timing and question intact. '+t)
ORDER=['04T','04C','11C','11T','07T','07C','06C','06T','02T','02C','09C','09T','03C','03T','08C','08T','05T','05C','12T','12C','01C','01T','10T','10C']
REPEATS=['09Tr','09Cr','04Cr','04Tr']
ORDER+=REPEATS
def plan():
    options=[(19*a+31*b,a,b,17*a+26*b-118)for a in range(5)for b in range(5)if 17*a+26*b>=118]
    return sorted(options)
if __name__=='__main__':print(plan())
