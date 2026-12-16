"""Separate 128K retention sentinel, one per unique weight set. No agent, tools or training."""
from base29 import *
import random
from agent29 import r
sys.path.insert(0,str(P/'qop20'))
import length20,run20
r.st.ROOT_BENCH=RUN
seed=930377
records=[
(.025,'Directory. The street project Alder Steps belongs to ward WL-708. Alder Street belongs to WL-780. The names are distinct.'),
(.177,'Register of works. For WL-708 the path upgrade is job JC-501. The seating job is JC-510. The path upgrade in WL-780 is JC-515.'),
(.322,'Final approval AG-12 for JC-501 authorizes 56 pavers. Design unit cost is $7.'),
(.467,'The paving crew assigned to JC-515 has final allowance 92 pavers under AG-32.'),
(.576,'Procurement translation. All changes referencing payment key PX-917 apply only to approval AG-12. Key PX-971 is for seating.'),
(.708,'Amended order AG-46, signed. Replace quantity on PX-917 with 63 pavers. Keep the unit cost unchanged.'),
(.827,'Amended order AG-64, signed. Increase the allowed quantity for JC-510 by 9 benches.'),
(.956,'A draft amendment AG-79 for JC-501 suggests 87 pavers, pending signature. This draft is not approved.')]
questions=[
('For the Alder Steps path upgrade, give the job code, current approved paver count and the ID of the signed order setting that count. Output these three fields in order separated only by spaces.','JC-501 63 AG-46'),
('For that same job, give its original approved quantity, original approval ID and the payment key. Use the same space-separated format, nothing else.','56 AG-12 PX-917'),
('The council signs AG-88 returning 8 of the currently approved pavers at the same unit cost. The draft is still unsigned. Give the remaining count, total cost in whole dollars without a currency symbol, then the new signed order ID. Use the same format.','55 385 AG-88')]
def layout():
    gen=random.Random(seed);a=[]
    for i in range(5900):
        n=gen.choice(['Bracken','Saltern','Quartz','Cove','Archway'])
        action=gen.choice(['inspect drainage','check footbridge','count fixtures','approve estimates','verify dispatch'])
        a.append(f'Row {i+1}, district {n}. Work item WD-{gen.randint(1100,9800)}. Request to {action}. Quantity {gen.randint(11,174)}. Approved district memo KL-{gen.randint(20,99)}.')
    return a
def document(rows,n,pad):
    items=rows[:n]
    for frac,text in reversed(records):items.insert(round(n*frac),text)
    return '\n'.join(['City maintenance journal. Follow linked identifiers. Signed amendments override earlier quantities. Ignore unsigned proposals.',*items,'End of city register.'+' ok'*pad,questions[0][0]])
def prepare(z):
    def count(text):return len(z['call']('/tokenize',dict(content=text,add_special=False),timeout=150)['tokens'])
    rows=layout();target=131072-55;n=3250
    for _ in range(8):
        size=count(document(rows,n,0));pad=target-size
        if 10<=pad<260:break
        n=round(n*(target-120)/size)
    assert n<len(rows) and 0<=pad<400
    body=document(rows,n,pad);assert count(body)==target
    pin(OUT/'long-layout.json',dict(rows=n,pad=pad,sha=digest(body.encode()),body=target,
        depths=[count(body[:body.index(text)])for _,text in records]))
    return body
def plan():
    return pin(OUT/'long-plan.json',dict(code=sha(H/'long29.py'),system=length20.SYSTEM,seed=seed,questions=questions,records=records,
        aim='Supplemental two-checkpoint retention control. A and B with the identical native template and 131072 input positions including framing, then two warm turns. Same R4 weights in C. It is not a Desktop long-context test. No inclusion in the 32 scores. Require each exact field, track formatting separately.'))
def go():
    print(plan(),now(),flush=True)
    with r.st.reserve('long')as root:
        for step,arm in enumerate(['B','A']):
            tag,_=mapping(arm);f=OUT/f'long-{arm}.json'
            if f.exists():continue
            path=root/arm
            with r.use(path,tag,split=False)as z:
                first=prepare(z);msgs=[dict(role='system',content=length20.SYSTEM)];replies=[]
                for j,(msg,want)in enumerate(questions):
                    msgs.append(dict(role='user',content=first if j==0 else msg))
                    out=run20.request(z,str(j),msgs,False,192,reset=j==0,timeout=775)
                    exact=out['text'].strip()==want
                    out.update(exact=exact,fields=re.findall(r'\b(?:[A-Z]{2}-\d+|\d+)\b',out['text'].upper())==want.split())
                    replies.append(out);save(path/'replies.json',replies)
                    print(arm,j,out['input'],out['cached'],out['fields'],out['wall'],now(),flush=True)
                    msgs.append(dict(role='assistant',content=out['text']))
            assert replies[0]['input']==131072 and replies[0]['cached']==0
            d=run20.record(path,replies);save(f,d)
if __name__=='__main__':
    if '--live'in sys.argv:go()
    else:print(plan())
