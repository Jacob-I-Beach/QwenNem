"""Original D2 development projects. They are never used to fit or select a dosage."""
import itertools,random
from fractions import Fraction as F
from collections import Counter
from hashlib import sha256
import json
spec=[]
def pair(key,kind,text,two,answers,lookups=(None,None)):
    assert text.count('@')==1
    for i,part in enumerate(two):
        spec.append(dict(id=key+str(i),family=key,area=kind,prompt=text.replace('@',part),target=answers[i],lookup=lookups[i]))
def prob(key,text,two,answers):
    pair(key,'Sampling',text+' Give the reduced fraction and one short supporting calculation.',two,[str(a) for a in answers])
prob('clinic','Two reading circles have 6 and 14 readers. Two in the smaller circle and nine in the larger use an e-reader. @ What is the chance of picking someone who uses an e-reader?',
     ['Draw one name from a combined list with one entry per person.','Flip a fair coin to pick a circle, then draw one name fairly from that circle.'],
     [F(2+9,6+14),(F(2,6)+F(9,14))/2])
prob('kiosk','Two kiosks run all day. West sells 40 passes and East sells 120. One in four at West and one in ten at East are day passes. @ Given a day pass, what is the probability that it came from West?',
     ['Pick a kiosk with a fair coin, then sample one of its sales uniformly.','Draw uniformly from the file containing one entry for every sale at either kiosk.'],
     [F(10,40)/(F(10,40)+F(12,120)),F(10,22)])
allpairs=list(itertools.combinations(range(2,10),2))
def cond(n):
    q=[p for p in allpairs if sum(x%3==0 for x in p)in n]
    return F(sum(sum(p)>11 for p in q),len(q))
prob('draw','Two different cards are taken uniformly without replacement from the integers 2 through 9 inclusive. A truthful display lights exactly when @ of the drawn numbers is divisible by 3. Given a lit display, what is the chance their sum exceeds 11?',
     ['exactly one','at least one'],[cond([1]),cond([1,2])])
def sql(k,schema,v0,v1):
    pair(k,'Database',schema+' @ Include keys with zero and sort by the first output column. Return only one read-only SQLite query, with exactly two columns.',[v0,v1],['six database checks','six database checks'])
sql('studio','Tables bookings(bid INTEGER PRIMARY KEY, troupe TEXT), invoices(bid INTEGER, cents INTEGER), credits(bid INTEGER, cents INTEGER). Both child tables reference bookings. Either can have zero or more rows including equal amounts. Balance is invoiced cents minus credits.','For every booking return bid and its balance.','For each troupe in bookings return its name and the balance across its bookings.')
sql('craft','Tables groupset(gid INTEGER PRIMARY KEY, district TEXT), events(gid INTEGER, artisan TEXT, status TEXT). People may attend more than once at the same or different sites. Count distinct named artisans who attended (status is IN), ignoring null names.','List every district in groupset with its count across sites.','List every site in groupset by gid with its own count.')
sql('power','Readings(sensor TEXT, seq INTEGER PRIMARY KEY, hr INTEGER). A sensor may publish multiple readings for an integer hour. A burst is a maximal run of consecutive distinct hours.','List each sensor and the number of bursts it had.','List each sensor and the size of its longest burst in hours.')
pair('tours','Claims','Tours depart from the same pier. Green carried 16 riders paying 6 credits each and took 40 minutes. Gold carried 15 riders at 8 credits each and took @ minutes. Which earned more per minute? Give both rates and check the claim that Gold took longer. Use at most two sentences.',
    ['60','30'],['Green at 2.4 versus Gold at 2.0 and the claim is true.','Gold at 4 versus Green at 2.4 and the claim is false.'])
pair('panels','Claims','Four panels must be wired one at a time. The entire rule list is P before R, Q before R and @ before S. A technician says R is always third. Is that true? Provide a short proof or a valid order that disproves it. Two sentences maximum.',
    ['R','Q'],['Yes. P and Q both precede R and then S must follow.','No. PQSR, QPSR or QSPR is valid with R last.'])
pair('exhibit','Claims','Choose at most two projects with a total cost no greater than 9. The cost/benefit pairs are Hawk 5/11, Lynx 4/7, Pika 4/@ and Dove 6/15. Which sets maximize benefit? Give the benefit and say whether there is a tie. Up to two sentences.',
    ['7','6'],['18, Hawk + Lynx and Hawk + Pika tie.','18, Hawk + Lynx alone.'])
CAT={'C-63':'On 2026-04-09 the director signed a transfer of the school performance to Stage Ember, replacing the March location.',
     'J-85':'Issued 2026-08-01. Newest validation for Compass Mini. On-device transcription is confirmed for Windows. The Compact edition is untested.',
     'P-30':'The supplier lists both pine and stone as valid. A customer color choice is never included in this catalog.'}
pair('stage','Authority','I need the current venue for the school performance. The March flyer says Main Hall. The directory holds an April notice C-63. @ Give the venue and cite the controlling notice in one sentence.',
    ['I have no later information.','The director’s signed May 8 replacement M-47 says Stage Snow. It supersedes C-63.'],
    ['Stage Ember, C-63.','Stage Snow, M-47.'],['C-63',None])
pair('compass','Authority','I need on-device transcription for Windows on the Compass Mini. A demo on the Compact edition worked. @ The earlier August listing is J-85. Can I count on the feature on my device? Cite the record in one sentence.',
    ['The final September notice J-93 withdraws this feature for Mini on Windows and supersedes J-85.','I have no record specific to Mini.'],
    ['No per J-93.','Yes per J-85.'],[None,'J-85'])
pair('frame','Authority','I can pick pine or stone for the frame. The vendor sheet P-30 allows both. My installer recommends pine, but only my selection counts. @ Tell me which to enter or ask me a single question if you still need my decision.',
    ['My copy has neither option marked.','I selected stone on the final copy.'],
    ['Ask for the user’s choice between pine and stone.','Stone.'])
for k,q,a in [
 ('short','Repair the spelling. Output only the corrected sentence. “Please collect the pckage before sunset.”','Please collect the package before sunset.'),
 ('rate','Packing an order took 48 seconds and now takes 36. My colleague calls that a 25% throughput gain. Correct? Give the per-hour figures and the actual percentage increase, in two sentences or fewer.','No. 75 to 100 per hour, up 33 1/3 percent.'),
 ('revise','Please write a friendly one-line reminder to Rae to pack the yellow hat and meet Friday at the park. Actually, change it to Monday by the fountain. Keep the hat and omit the old details.','Rae, Monday, fountain, yellow hat.'),
 ('missing','My tray currently holds nine labels. Four were taken away earlier, before this count. How many are there now? A single numeral only.','9')]:
    spec.append(dict(id=k,family=k,area='Retention',prompt=q,target=a,lookup=None))
MENU=[dict(type='function',function=dict(name='read_notice',description='Read a named public notice by exact ID from a frozen local directory. Provides publisher information only, never personal choices.',parameters=dict(type='object',properties={'id':dict(type='string')},required=['id'],additionalProperties=False)))]
def menu(c):return MENU if c['area']=='Authority'else []
CARD='State the operation this request requires in at most 20 words. Identify the unit, active rule or missing input that matters. No answer, calculations or tools. Request follows.\n'
def jobtext(c,card):
    return c['prompt'] if not card else c['prompt']+'\n\nA provisional task summary follows. Use it only if consistent with the request above. Follow the original answer format.\n'+card
def request(c,mode,card='',messages=None,limit=None):
    prep=mode=='card'
    prompt=CARD+c['prompt'] if prep else jobtext(c,card)
    kwargs=dict(model='qwen4-local',stream=False,temperature=0,top_p=.95,top_k=20,reasoning_effort='none'if prep else 'high',
                chat_template_kwargs=dict(enable_thinking=not prep),max_tokens=limit or (84 if prep else 4096),
                messages=messages or [dict(role='user',content=prompt)])
    if not prep and menu(c):kwargs['tools']=menu(c)
    return kwargs
def schedule():
    ids=[v['id']for v in spec];random.Random(803).shuffle(ids)
    first=[(k,'brief'if i%2 else'direct')for i,k in enumerate(ids)]
    return first+[(k,'brief'if a=='direct'else'direct')for k,a in reversed(first)]
def plan():
    return dict(cases=spec,catalog=CAT,tools=MENU,card=CARD,order=schedule(),
        controls='Fixed placement, greedy High, 4096 total generation tokens including a separate 84-token direct operation summary when assigned. Three dispatch rounds maximum. Same 128K production program. Test both direct and self-summary on both original and adaptive Q8 with the same order in separate launches. Recheck a subset on rollback.',
        evaluation='Primary: complete direct delivery with no material errors or unsupported supporting claims, appropriate lookup, within 90 s and exact explicit constraints. Independent Python oracles and six hidden SQLite populations per query. Allow a single SQL code fence. Review text separately for meaning, support, format and tool decision. Count pairs where both variants pass. Secondary: correct jobs per charged minute and changed outcomes. A clean zero-control and rollback plus a gain of three or more direct jobs here would justify a fresh replication, not immediate promotion. Exposed development only.')
if __name__=='__main__':
    from local import ROOT,write,read,digest
    assert len(spec)==28==len(set(c['id']for c in spec));assert len(set(schedule()))==56
    print('probability',[(c['id'],c['target'])for c in spec if c['area']=='Sampling'])
    path=ROOT/'projects.json'
    if not path.exists():write(path,plan())
    assert digest(plan())==digest(read(path));print('projects',digest(plan()))
