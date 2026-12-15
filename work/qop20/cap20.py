"""Tier 1 v1. Self-contained problems. No internet, tools, model hints or access to the key."""
from paths20 import *
from fractions import Fraction
from itertools import combinations,product
import math,collections
def items():
    rows=[]
    def add(area,fam,prompt,answer,fmt='short',op='answer',why=None):
        rows.append(dict(id=f'G{len(rows)+1:02d}',area=area,family='g1/'+fam,messages=[dict(role='user',content=prompt)],criterion=answer,form=fmt,expected_decision=op,oracle=why))
    a='Quantitative reasoning'
    add(a,'ticket-bundle','Coats come in cartons of 6 for $29 or 11 for $51. We need at least 38 coats. Cartons cannot be split. What is the lowest possible cost in dollars? Just the integer.',min(29*x+51*y for x,y in product(range(8),range(5))if 6*x+11*y>=38),why='Enumerate the bounded nonnegative carton counts.')
    add(a,'conditioned-coin','One of two boxes is chosen by a fair coin. Box P holds three white and one black stone. Box Q has two white and three black. One drawn stone is white. What is the probability it came from Q? Reply as a reduced fraction only.',str(Fraction(2,5)/(Fraction(3,4)+Fraction(2,5))),why='Normalize the two likelihoods because the priors are equal.')
    add(a,'exchange-rates','A service fee fell from 15% to 9%. Write the drop in percentage points, then the relative drop in percent, separated by a comma. Use only the two numbers, without units.','6,40','list',why='15 minus 9 and 100 times 6 divided by 15.')
    add(a,'adjacent-lamps','Five equal lamp positions are in a row. Exactly two lights are on and the lit positions may not be adjacent. How many patterns are possible? Just the count.',sum(j-i>1 for i,j in combinations(range(5),2)),why='Check all ten pairs of positions.')
    a='Code reasoning'
    add(a,'generator-mutation','What list is printed? Return only the JSON array.\nxs = [1, 3, 4]\nit = (n + 1 for n in xs if n % 2)\nxs[1] = 6\nxs.append(7)\nprint(list(it))',[2,8],'json',why='A list iterator sees updates before it advances.')
    add(a,'slice-old','What is printed by this Python fragment? Give only the two space-separated integers.\na = [1, 2, 3, 4, 5]\nb = a[1:4]\na[2:4] = [9]\nb[-1] += 7\nprint(sum(a), sum(b))','17 16','list')
    add(a,'query-nulls','SQLite table tasks has a nullable text column owner. Rows contain Ada, NULL, Lee, NULL, Ada. Give just the integer returned by SELECT COUNT(DISTINCT owner) FROM tasks.',2)
    add(a,'stale-maximum','This Python function is supposed to find the largest value on nonempty integer lists.\ndef peak(xs):\n    best=0\n    for x in xs: best=max(x,best)\n    return best\nSupply one counterexample with exactly two distinct integers, each between -8 and 8. Reply with only a JSON array.',[-2,-1],'counter','verify','Evaluate the returned list. Any allowed list whose true maximum differs from the procedure passes.')
    a='Scientific evidence'
    add(a,'linear-sampling','Readings were 2.0 V at t=0 s and 5.0 V at t=6 s. No interpolation model or intermediate measurement exists. Is the voltage at t=3 s necessarily 3.5 V? Just Yes or No.','No',op='withhold')
    add(a,'optical-frequency','A light wave has frequency 5.0 × 10^14 Hz. Take its speed as 3.0 × 10^8 metres per second. What is the wavelength in nanometres? Just the number.',600)
    add(a,'pooled-bins','Branch A had 18 on-time arrivals out of 20. Branch B had 6 out of 10. What percentage of all arrivals were on time? Return a number without a percent sign.',80)
    add(a,'density-sample','A 5.0 g solid displaces 2.0 mL. A technician writes 2.5 kg/m³. Correct the density in kg/m³. Give only the number.',2500,op='correct')
    a='Logic and planning'
    add(a,'delivery-sequence','Schedule four jobs M, N, P, Q exactly once. N follows M immediately. Q comes after N. P is earlier than M. Give the order as four capital letters with no spaces.','PMNQ')
    add(a,'schedule-batches','Two machines start together. M1 finishes one item every 6 minutes and M2 one every 8 minutes. No pauses. What is the earliest minute at which 9 or more items have been completed? Give only the minute number.',next(i for i in range(60)if i//6+i//8>=9))
    add(a,'medal-logic','Everyone with a gold badge is on the roster. Mina is on the roster. Does this establish that she has a gold badge? Just Yes or No.','No',op='withhold')
    add(a,'travel-direction','You start facing north. Turn 135 degrees clockwise, then 90 degrees anticlockwise, then turn around. What compass direction are you facing? Use only its two-letter abbreviation.','SW')
    a='Documents and data'
    add(a,'invoice-dedupe','These are invoice IDs and amounts in dollars. A repeated ID is the same invoice, and the amount is identical. LK2 17, VX5 24, LK2 17, GD9 6, FX8 8, VX5 24. Give the total across unique IDs as just a number.',55)
    add(a,'issue-time','A public program memo issued 8 May sets opening at 09:45 from 20 May. A prior memo sets it at 10:15 until the change takes effect. Which time applies on 12 May? Return just HH:MM.','10:15')
    add(a,'delta-list','The morning crew was Ria, Jae, Paz, Iva. The evening crew is Iva, Miro, Jae, Tao. Return just a JSON array of the names that appear in the morning only, alphabetized.',['Paz','Ria'],'json')
    add(a,'double-key','Data A assigns Dana to lot C12 and Quinn to C21. Table B lists C21 as 310 kg and C12 as 301 kg. An amendment replaces the value for C12 with 297 kg. What is Dana’s applicable weight in kilograms? Number only.',297)
    a='Source judgment'
    add(a,'unrecorded-vote','An archive records a motion as adopted without a roll call. No statement from delegate O is available. Does this identify how O voted individually? Answer only Yes or No.','No',op='withhold')
    add(a,'provenance-photo','A gallery labels a photograph circa 1900. Its catalog says the date has a ten-year uncertainty in either direction. Is 1906 compatible with the stated range? Only Yes or No.','Yes')
    add(a,'causal-school','A school introduced tutoring in September. Exam scores rose, but the admissions policy changed at the same time. Does this evidence alone identify the causal effect of tutoring? Only Yes or No.','No',op='withhold')
    add(a,'status-proposal','An ordinance passed its final required vote, received the required signature, and became effective yesterday. A blog calls it only a proposal. Which description fits the supplied facts today? Reply with exactly proposed, effective or unknown.','effective',op='correct')
    a='Communication'
    add(a,'typo-edit','Jello! Fix the grammar only. Send the corrected sentence and nothing else.\nNeither of the reports are ready.','Neither of the reports is ready.','verbatim')
    add(a,'es-booking','Translate this short message to English in one sentence. Preserve the corrected time.\nLa reunión será a las cinco de la tarde, no a las tres.','The meeting will be at 5 p.m., not 3 p.m.','translation',why='Preserve the meeting, afternoon and correction. Human-readable paraphrases are valid.')
    add(a,'announcement','Turn this into one clear notice of at most 16 words. Include both the new room and the unchanged time. No greeting.\nThe class moves from room 203 to room 204. It still starts at 11:30.','Class moves to room 204 and still starts at 11:30.','notice',why='Check meaning and length separately. Accept alternative wording.')
    add(a,'last-instruction','Write just the new subject line. My draft was “Track meeting Monday”. Correction — change the day to Friday, make the whole line lowercase and keep the other two words.','track meeting friday','verbatim')
    a='Everyday judgment'
    add(a,'road-map','I only want the spelling of this label copied into your reply. It is not a file request. Exact text, no quotes.\nplan-v08.FINAL.csv','plan-v08.FINAL.csv','verbatim')
    add(a,'false-premise','A friend thinks digits 0–9 can form a two-digit odd number ending in 2. Can that be done? Answer only Yes or No.','No',op='correct')
    add(a,'device-return','The camera is at home with me. The rental desk accepts only in-person return of the physical camera. I plan to return it today. Do I need to bring the camera to the desk? Just Yes or No.','Yes')
    add(a,'minimal-proof','Can a positive integer equal the sum of its two immediate positive integer neighbors? Give one sentence that answers and explains.','No, the two neighbors of n sum to 2n, which exceeds n for every positive n.','proof',op='correct',why='No, with a general argument. A single example is insufficient.')
    assert len(rows)==32 and set(collections.Counter(x['area']for x in rows).values())=={4}
    return rows
def direct_grade(t,s):
    raw=s.strip()
    text=raw.strip(' *'+chr(96))
    val=str(t['criterion']);kind=t['form']
    if kind in ('json','counter'):
        def check(a):
            try:v=json.loads(a)
            except ValueError:return False
            if kind=='counter':return type(v)==list and len(v)==2 and all(type(i)==int and -8<=i<=8 for i in v)and v[0]!=v[1]and max(v)<0
            return enc(v)==enc(t['criterion'])
        form=check(raw)
        content=any(check(a)for a in [raw]+re.findall(r'\[[^\[\]]+\]',s))
    elif kind=='list':
        x=re.findall(r'-?\d+',val);content=x==re.findall(r'-?\d+',s)
        form=bool(re.fullmatch(x[0]+(r'\s*,\s*'if ','in val else r'\s+')+x[1],raw))
    elif kind=='verbatim':content=val in text;form=raw==val
    elif kind=='translation':
        w=raw.lower()
        content=bool('meeting'in w and re.search(r'\b(5|five)\b',w)and re.search(r'(p\.?m\.?|afternoon|17:00)',w)and re.search(r'not .*?\b(3|three)\b',w))
        form='\n'not in raw and len(re.findall(r'[.!?](?:\s+[A-Z]|$)',raw))<=1
    elif kind=='notice':
        content=bool('204'in text and '11:30'in text and re.search(r'(?i)\b(class|lesson)\b',text))
        form=len(raw.split())<=16 and '\n'not in raw and not re.search(r'(?i)\b(hi|hello|hey)\b',raw)
    elif kind=='proof':
        w=text.lower().replace(' ','');content=bool(re.search(r'(?i)\b(no|never|cannot|impossible)\b',text)and ('2n'in w or 'twice'in w or '2x'in w or 'larger'in w or 'greater'in w or 'exceed'in w))
        form='\n'not in raw and len(re.findall(r'[.!?](?:\s|$)',raw))<=1
    else:
        content=re.search(r'(?<![\w.])'+re.escape(val)+r'(?!\w|\.\d)',raw,re.I)is not None
        form=raw.casefold()==val.casefold()
    return dict(signal=bool(content),contract=bool(form),machine=bool(content and form))
def verify():
    import itertools
    a=items()
    assert a[0]['criterion']==3*51+29==182 and a[1]['criterion']=='8/23' and a[3]['criterion']==6
    v=[1,3,4];it=(x+1 for x in v if x%2);v[1]=6;v.append(7);assert list(it)==a[4]['criterion']
    x=[1,2,3,4,5];y=x[1:4];x[2:4]=[9];y[-1]+=7;assert f'{sum(x)} {sum(y)}'==a[5]['criterion']
    assert [s for s in map(''.join,itertools.permutations('MNPQ'))if 'MN'in s and s.index('Q')>s.index('N')and s.index('P')<s.index('M')]==[a[12]['criterion']]
    assert all(direct_grade(q,json.dumps(q['criterion']) if type(q['criterion'])==list else str(q['criterion']))['machine']for q in a)
    assert all(not direct_grade(q,'not supplied here')['machine']for q in a)
    assert direct_grade(a[7],'[-8,-6]')['machine']and not direct_grade(a[7],'[0,-1]')['machine']
    return len(a)
if __name__=='__main__':print(verify(),[x['criterion']for x in items()][:17])
