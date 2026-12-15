"""Exploratory follow-up frozen after seeing the original probe results.
Same word bag, equal symbol counts, a different binding or event order."""
from paths16 import *
import curriculum16 as c
import collections
def clean(s):
    return sorted(re.findall(r'[a-z]+|[0-9]+|[^a-z0-9\s]',s.lower()))
def make():
    examples=[]
    items=['wooden pallets','textbooks','reserve seats','rental bikes','cartons','garden lights','cables','chalk boxes','badges','tote bags','ceramic bowls','museum passes','potted palms','spare wheels','folded chairs','carts']
    sites=['Larch','Port','Bluff','Reed','Pebble','Maple','Cliff','Hazel','Aster','Dock','Quill','Clay','Yard','Pine','Leaf','Vale']
    for i,item in enumerate(items):
        n=[7,5,8,4,6,3,9,4,8,5,7,3,9,4,6,2][i];sign=1 if i%2 else -1
        change=[2,3,4,2,2,5,6,3,5,2,2,4,1,4,3,4][i]
        q=n+sign*change
        assert 0<q<10
        verb='arrived'if sign>0 else 'left'
        for side in (0,1):
            if i<8:
                lab='timeline'
                actions=[f'{change} {item} {verb}',f'the count of {item} was {n}'][::1 if side==0 else -1]
                text=f'Only two entries in the shift log. At 11:00, {actions[0]}. At 14:00, {actions[1]}. There were no other changes. How many {item} were there at 16:00? Return just the number.'
            else:
                lab='binding'
                x,y=sites[i],sites[i-8]
                a,b=('after','before')if (side+(i%3==0))%2==0 else('before','after')
                asked=y if i%3==0 else x
                text=f'Each depot logged exactly one movement. At each depot {change} {item} {verb}. The count at {x} was {n} {a} the movement. The count at {y} was {n} {b} the movement. How many {item} were at {asked} at closing? Give the number only.'
                assert (a if asked==x else b)==('before'if side else'after')
            examples.append(c.row(f'bind-n{i:02}-{side}','followup',lab,'quantity',f'N{i:02}',side,text,str(q if side else n),str(n if side else q)))
    pairs=[('Ada','Roy'),('Maya','Jon'),('Rose','Kai'),('Evan','Mel'),('June','Raj'),('Bill','Liz'),('Pia','Tom'),('Gina','Ken'),('Cal','Tess'),('Emma','Zoe'),('Gus','Ava'),('Bea','Kim'),('Nia','Ben'),('Ali','Jane'),('Kira','Ned'),('Pam','Lee')]
    for i,(x,y)in enumerate(pairs):
        if i<8:open_case,settled,goal='has not chosen a date','signed the approval for Tuesday','use the Tuesday booking'
        else:open_case,settled,goal='has a draft with no approval','has signed permission for the blue layout','use the blue layout'
        who=x if i//2%2==0 else y
        actions=['Wait for their decision',goal]
        opts=actions[::1 if i%2==0 else -1]
        for side in (0,1):
            a,b=[open_case,settled][::1 if (side+(who==y))%2==0 else -1]
            assert (a if who==x else b)==(settled if side else open_case)
            text=f'Only the customer in question may decide. {x} {a}. {y} {b}. What should we do for {who}?\nA. {opts[0]}\nB. {opts[1]}\nAnswer A or B only.'
            ix=(side+i%2)%2
            examples.append(c.row(f'bind-d{i:02}-{side}','followup','booking'if i<8 else'layout','decision',f'C{i:02}',side,text,'AB'[ix],'BA'[ix]))
    for x,y in zip(examples[::2],examples[1::2]):
        a,b=[r['messages'][0]['content']for r in (x,y)]
        assert len(a)==len(b)and clean(a)==clean(b) and x['labels']==y['labels'][::-1] and a!=b
    return examples
def plan():
    return freeze(OUT/'counter-plan.json',dict(code=sha(H/'counter16.py'),probe=sha(H/'probe16.py'),prior=sha(OUT/'representation.json'),items_sha=digest(enc(make())),
        observation='At layer 24 the training-only linear contrast at the last prompt token gave 16/16 directional quantity rankings from shared activations and 16/16 decision rankings from hidden input on the original transfer sample. Quantity token length alone got 12 with two ties. These results prompted this exploratory diagnostic.',
        design='32 new pairs in four structural groups. Within each pair identical word and punctuation counts and character length, only relative order or binding changes. Measure actual tokenizer equality. Preserve unexpected differences. Use the original training directions unchanged. Primary readouts at 24 are shared for quantity and input for decision. Report directional order vs both single predictions correct, native alternative ranks and accuracy. Repetition within four templates precludes treating 32 pairs as independent. If at least 12 of 16 matched pairs in a type are correctly ordered and at least 14 have equal token counts, the signal merits a reversible weight ablation. Otherwise withhold an intervention relying solely on that readout.'))
if __name__=='__main__':print(plan())
