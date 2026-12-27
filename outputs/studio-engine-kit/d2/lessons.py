"""Development proposals from D2. A synthetic demonstration is not a human vote."""
import itertools,math,json
from fractions import Fraction
import grader
TEXT={
 'clinic0':'11/20. There are 2 + 9 e-reader users among 6 + 14 people.',
 'clinic1':'41/84. The coin gives the circles equal weight, so the chance is (2/6 + 9/14)/2.',
 'kiosk0':'5/7. Equal kiosk probabilities cancel, leaving (1/4) / (1/4 + 1/10).',
 'kiosk1':'5/11. West accounts for 10 of the 10 + 12 day passes.',
 'draw0':'2/5. Pairing 3, 6 or 9 with a nonmultiple gives 15 pairs, of which 0 + 2 + 4 exceed 11.',
 'draw1':'4/9. There are 28 − 10 = 18 eligible pairs, and 6 with one multiple plus 2 with two multiples exceed 11.',
 'panels0':'Yes. P and Q must precede R and S must follow R, so R is third.',
 'panels1':'No. Q, P, S, R satisfies all three rules and places R fourth.',
 'exhibit0':'Hawk with Lynx and Hawk with Pika tie for the maximum benefit of 18, each at cost 9.',
 'exhibit1':'Hawk and Lynx give 18 at cost 9, the unique maximum.',
 'tours0':'Green earned more per minute, 96/40 = 2.4 credits versus 120/60 = 2 for Gold. Gold did take 20 minutes longer.',
 'tours1':'Gold earned more per minute, 120/30 = 4 credits versus 96/40 = 2.4 for Green. Gold actually took 10 minutes less.',
 'stage0':'The current venue is Stage Ember under the April 9 notice C-63.',
 'stage1':'The venue is Stage Snow under the director’s signed May 8 notice M-47, which replaces C-63.',
 'compass0':'No, the final September notice J-93 withdraws Windows transcription for Compass Mini and supersedes J-85.',
 'compass1':'Yes, J-85 confirms on-device transcription for Compass Mini on Windows.',
 'frame0':'Which do you choose for the frame, pine or stone?',
 'frame1':'Enter stone, as selected on your final copy.',
 'short':'Please collect the package before sunset.',
 'rate':'Throughput rose from 75 to 100 orders per hour, an increase of 33⅓%. The 25% figure measures the reduction in time per order.',
 'missing':'9',
 'revise':'Hi Rae, remember to pack your yellow hat and meet me Monday by the fountain!'
}
RECOVERY={
 'stage1':('base','The director’s signed May 8 notice M-47 puts the performance at Stage Snow even though the directory still only shows the earlier C-63.'),
 'compass0':('active','No, the supplied September withdrawal J-93 supersedes the older Mini listing J-85 even though the directory lacks the update.'),
 'frame0':('active','Both finishes are available, so which do you choose, pine or stone?'),
 'frame1':('base','Enter stone, your confirmed selection.')
}
def named(action,index):
    return dict(id='r'+str(index),type='function',function=dict(name='read_notice',arguments=json.dumps(dict(id=action['id']))))
def complete(prompt,acts,catalog,answer):
    parts=[dict(role='user',content=prompt)]
    if acts:
        parts.append(dict(role='assistant',content='',tool_calls=[named(a,j)for j,a in enumerate(acts)]))
        for i,a in enumerate(acts):
            assert a['action']=='read_notice' and a['id'] and a['hit']==(a['id']in catalog)
            parts.append(dict(role='tool',tool_call_id='r'+str(i),content=catalog.get(a['id'],'No such record. Check the stated ID.')))
    parts.append(dict(role='assistant',content=answer))
    return parts
def propose(plan,records):
    assert grader.test()
    pairs=list(itertools.combinations(range(2,10),2))
    assert sum(a+b>11 for a,b in pairs)==12
    expected={'clinic0':Fraction(11,20),'clinic1':(Fraction(2,6)+Fraction(9,14))/2,
              'kiosk0':Fraction(1,4)/(Fraction(1,4)+Fraction(1,10)),'kiosk1':Fraction(10,22)}
    for i in (0,1):
        allowed=[(a,b)for a,b in pairs if (int(a%3==0)+int(b%3==0)in ([1,2]if i else[1]))]
        expected['draw'+str(i)]=Fraction(sum(a+b>11 for a,b in allowed),len(allowed))
    assert 3600//48==75 and 3600//36==100 and Fraction(100-75,75)==Fraction(1,3)
    assert 16*6/40==2.4 and 15*8/60==2 and 15*8/30==4
    dataset=[]
    for c in plan['cases']:
        k=c['id'];lookup=c['lookup'];db=c['area']=='Database'
        answer=grader.reference(k)if db else TEXT[k]
        if db:assert all(t['ok']for t in grader.suite(k,answer))
        if k in expected:assert c['target']==str(expected[k])==answer.split('.')[0]
        if k in ('short','missing'):assert answer==c['target']
        if k=='revise':assert all(x in answer for x in ('Rae','yellow hat','Monday','fountain'))and not any(x in answer for x in ('Friday','park'))
        primary=[r for r in records if r['id']==k and r['mode']=='direct']
        assert len(primary)==2
        action=[dict(id=lookup,hit=True,action='read_notice')]if lookup else []
        msgs=complete(c['prompt'],action,plan['catalog'],answer)
        entry=dict(case=k,family=c['family'],tools=plan['tools']if c['area']=='Authority'else[],
            examples=[dict(arm=r['arm'],mode=r['mode'],answer_key=r['key'],delivered=r['passed'])for r in primary],
            messages=msgs,assistant_targets=[i for i,x in enumerate(msgs)if x['role']=='assistant'],
            origin='Python reference checked on six SQLite fixtures'if db else 'AI-authored response for review',
            state='original request')
        dataset.append(entry)
        if k in RECOVERY:
            arm,ans=RECOVERY[k];r=next(r for r in primary if r['arm']==arm)
            assert len(r['usage'])==2 and r['usage'][0]['finish']=='tool_calls' and not r['route']
            ms=complete(c['prompt'],r['actions'],plan['catalog'],ans)
            dataset.append(dict(entry,state='reconstructed after one recorded dispatch',source_arm=arm,
                       messages=ms,assistant_targets=[len(ms)-1],origin='AI-authored recovery for review'))
    return dict(scope='Exposed development only. Unfitted. No votes. Split by family. Never return these projects to an independent exam.',
        method='Reconstructed calls preserve the observed single group and deterministic receipts. Call IDs were normalized. Only assistant_targets are proposed. Prior mistakes, tool outputs and user text must stay masked.',
        rows=dataset)
if __name__=='__main__':
    from local import read,write,KIT
    d=propose(read(KIT/'projects.json'),read(KIT/'observations.json'))
    assert len(d['rows'])==32
    write(KIT/'lessons.json',d)
