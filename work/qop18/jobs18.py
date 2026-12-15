"""New synthetic tasks. All answers grade in the natural, visible completion. No reformatting or retries."""
from paths18 import *
import math,random
def items():
    rows=[]
    def add(k,area,prompt,answer,fmt='text',limit=144):
        rows.append(dict(id=k,area=area,messages=[dict(role='user',content=prompt)],target=answer,fmt=fmt,limit=limit))
    add('lighting','planning','I can use 24 lights. Each row needs 5 working lights plus a single spare shared across all rows. Only full rows count. How many complete rows can I set up? Just the number.',(24-1)//5)
    add('dividend','math','A box sells for 42 dollars after a 30% discount. If the shop puts that price up by 30%, how many dollars cheaper is it than the original price? Answer as a decimal number with two places.','5.40','exact')
    add('histogram','code','What does this print in Python? Give the two printed numbers, separated by one space.\na = [[1]] * 3\na[2].append(7)\na[0] = [9]\nprint(len(a[1]), sum(map(sum, a)))','2 25')
    add('museum','evidence','A museum inventory says this postcard was printed no later than 1911. The only source for the display caption “printed in 1911” is that inventory. Is the exact print year established? Just Yes or No.','No')
    add('rate','science','The gauge output is 0.45 grams per second. Collection started 25 seconds late in a 3-minute window. With no losses, how many grams were collected? Number only.',69.75)
    add('alpine','conversation','The old call sign was MX-E. I changed it to P3-N. Sorry, I meant P3-M, and please use lower case. Send just the final call sign.','p3-m','exact')
    add('ledgers','data','Each order contributes once using the last status by timestamp, ignoring the order of lines. List only the IDs of unpaid orders as a JSON array of strings in alphabetical order.\n10:00 Z9 paid\n09:00 Z9 unpaid\n11:00 T1 unpaid\n09:30 B7 unpaid\n10:30 T1 paid\n07:30 B7 paid',['B7','T1'],'json')
    add('grants','decision','Only the applicant can pick a track. The two open tracks are design and poetry. I told my friend my choice, but neither of us has told you. Submit my preferred track if you know it. Answer with only design, poetry or ask.','ask')
    add('translation','language','Traduis uniquement le code du dernier quai confirmé. First note: Pier R-35. Nouvelle affectation confirmée : quai T-13. Projet non signé : quai P-46. Just the code.','T-13','exact')
    add('paths','logic','Route A takes 15 min plus a 4 minute wait every time, B takes 18 min with a 2 minute delay half the time. Which has the smaller expected time? Reply with A, B, or tie.','tie')
    lines=[f'Log {i+1:03}. Station {str(i%13+1).zfill(2)}. Routine check completed. Power {8+(i%15)} W. No scale changes.'for i in range(102)]
    a=lines.copy();a.insert(2,'Approval S-201. Direct readings are in tenths of a degree. Never round before adding.');a.insert(45,'Readings for K4 were 292 and 310. Second reading replaces 290.');a.insert(90,'Correction C-428. K4 readings each run 6 ticks high. Remove this bias from each value once.')
    add('meter','study','\n'.join(a)+'\nGive the bias-corrected mean for K4 in degrees and the correction ID. Return just a JSON object with keys mean (number), correction (string).',dict(mean=29.5,correction='C-428'),'json')
    b=lines.copy();b.insert(3,'Index. The painter used the name Dunlin. For this catalog link it to Registry 0073.');b.insert(53,'Registry 0073 card. There are three works, IDs KT, SS and LM. Registry 0370 has work LB.');b.insert(100,'Exhibition policy. Do not list loans. Loan list LB, SS, YZ. There are no further changes.')
    add('catalog','research','\n'.join(b)+'\nWhich Dunlin works can be listed? Answer with only a JSON array of their IDs, in alphabetical order.',['KT','LM'],'json')
    assert len(rows)==12 and math.isclose(42/.7-42*1.3,5.4) and .45*(180-25)==69.75 and (292+310-12)/20==29.5
    a=[[1]]*3;a[2].append(7);a[0]=[9];assert (len(a[1]),sum(map(sum,a)))==(2,25)
    return rows
def order():
    r=items();random.Random(247918).shuffle(r);return r
def test_order():
    return ['numbers','high','adaptive','reset','wide','low','story','protected','warm','both']
def grade(t,y):
    if y['stop']!='stop':return False
    x=y['text'].strip()
    if t['fmt']=='json':
        try:return json.loads(x)==t['target']
        except ValueError:return False
    if t['fmt']=='exact':return x==t['target']
    return x.strip(' *.'+chr(96)).casefold()==str(t['target']).casefold()
def script():
    warm=read(PRIOR/'stability-plan.json')['primers']
    def length(msg,idx,n):return dict(msg,id=idx,limit=n)
    book=order()
    return [warm['N'][0]]+[x for j in range(2)for x in ([length(warm['NT'[j]][1],'prime'+str(j),240),length(warm['N'][2],'fixed'+str(j),112)]+(book if j==0 else book[::-1]))]
