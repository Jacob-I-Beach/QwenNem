"""Paired interventions. Diagnostic examples were seen before; the new examples are separate."""
from paths17 import *
import collections,random
def new():
    out=[]
    def pair(i,topic,kind,texts,targets):
        words=[collections.Counter(re.findall(r'\w+|[^\w\s]',t.lower()))for t in texts]
        assert words[0]==words[1]and len(texts[0])==len(texts[1])and targets[0][0]!=targets[1][0]
        for side in [0,1]:
            out.append(dict(id=f'project{i:02}{side}',pair=f'P{i:02}',family=topic,kind=kind,side=side,target=targets[side],foil=targets[1-side],
                 messages=[dict(role='user',content=texts[side])],labels=[targets[side],targets[1-side]],lag=0))
    for i,(n,d,typ) in enumerate([(8,3,'tram'),(4,3,'ferry'),(9,5,'shuttle'),(5,2,'bus'),(6,2,'train'),(3,5,'coach')]):
        operation='left'if i%2==0 else 'boarded'
        count=n+(-1 if i%2==0 else 1)*d
        actions=[f'{d} riders {operation}',f'the clerk counted {n} passengers']
        def trip(a,b):return f'No other events happened on the {typ}. At the west stop, {a}. At the east stop, {b}. West came first. How many passengers were on board when the vehicle left the east stop? Reply with the integer only.'
        texts=[trip(*actions),trip(*actions[::-1])]
        if i%3==2:
            def alt(a,b):return f'The {typ} visited the east stop before the west stop. At the west stop {a}. At the east stop {b}. What was the count after both events? Just the number.'
            texts=[alt(*actions[::-1]),alt(*actions)]
        pair(i,'passenger log','quantity',texts,[str(n),str(count)])
    for j,(actor,other,n,d) in enumerate([('Amber','Cloud',4,3),('Coral','Mist',8,3),('Gale','Pebble',3,5),('Brook','Pond',7,3),('Foam','Drift',5,3),('Jade','Copper',8,6)]):
        verb='received'if j%2==0 else'lost'
        event='deposit'if j%2==0 else'charge'
        goal=other if j%3==1 else actor
        def text(a,b):return f'Two game accounts each {verb} {d} credits. Both ledgers show {n}. The {actor} snapshot was taken {a} the {event}. The {other} snapshot was taken {b} the {event}. How many credits does {goal} have once the change has been applied? Number only.'
        texts=[text('after','before'),text('before','after')]
        if goal==other:texts.reverse()
        pair(6+j,'credit snapshot','quantity',texts,[str(n),str(n+(d if j%2==0 else -d))])
    for j,(a,b) in enumerate([('Harbor','Lake'),('Flint','Reef'),('Alpine','Sunny'),('Garden','Pillar'),('Star','Birch'),('Twin','Green')]):
        goal=a if j%3 else b
        options=['Seek a decision','Use the west entrance']
        if j%2:options.reverse()
        def text(t,s):return f'The {a} tour {t}. The {b} tour {s}. What should the desk do for the {goal} tour?\nA. {options[0]}\nB. {options[1]}\nGive just the letter.'
        words=['has not decided which entrance to use','has selected the west entrance in writing']
        texts=[text(*words),text(*words[::-1])]
        if goal==b:texts.reverse()
        pair(12+j,'entrance authority','decision',texts,['AB'[j%2],'BA'[j%2]])
    for j,(a,b) in enumerate([('Raven','Oak'),('Creek','Blue'),('Poppy','Balm'),('West','Cloud'),('Grain','Pin'),('Slope','Ford')]):
        who=a if j%2 else b
        options=['Verify the current revision','Accept the test results']
        if (j//2)%2:options.reverse()
        def text(x,y):return f'Both products passed all checks at 09:00. At noon the {a} package was {x} and the {b} package was {y}. The tests only apply to the revision they ran on. What next for {who}?\nA. {options[0]}\nB. {options[1]}\nReply with A or B only.'
        words=['changed','unchanged'];texts=[text(*words),text(*words[::-1])]
        if who==b:texts.reverse()
        pair(18+j,'revision control','decision',texts,['AB'[(j//2)%2],'BA'[(j//2)%2]])
    return out
def familiar():
    return [dict(q,lag=0)for q in read(PRIOR/'counter-inputs.json')]
def token_position():
    # The 24 selected trials consist of both states for 3 pairs in each of four new groups.
    return [dict(r,lag=1)for i,r in enumerate(new())if (i//2)%6 in (0,2,4)]
def prompt_follow():
    return [dict(r,prefix='**')for i,r in enumerate(new())if (i//2)%6 in (0,2,4)]
def stability():
    rows=read(PRIOR/'transfer-inputs.json')
    used={r['id'] for r in read(PRIOR/'review.json')['observations']}
    chosen=[]
    for typ in ['quantity','decision']:
        # Include 4 prior delivery changes and 4 remaining anchors of each type.
        for hit in (True,False):
            q=[r for r in rows if r['split']=='transfer'and r['kind']==typ and (r['id']in used)==hit]
            random.Random(19074).shuffle(q);chosen+=q[:4]
    chosen+=new()[::6]
    random.Random(804).shuffle(chosen)
    assert len(chosen)==24
    return chosen
if __name__=='__main__':print(len(new()),len(familiar()),len(stability()),len(token_position()))
