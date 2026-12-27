"""Original, exposed D1 development problems. The model never receives a key."""
from itertools import product,permutations,combinations
from fractions import Fraction as F
from collections import Counter
from random import Random
cases=[]
def pair(key,area,request,a,b,check,answers,*,transfer=False,ref=None):
    assert request.count('~')==1
    for i,change in enumerate((a,b)):
        cases.append(dict(id=key+str(i),family=key,group=area,variant=i,transfer=transfer,prompt=request.replace('~',change),
                          check=check,answer=answers[i],lookup=ref and ref[i]))
def probability(key,question,a,b,guide,answers,**opts):
    pair(key,'Probability',question+' Give a reduced fraction and one short check of the counts.',a,b,guide,answers,**opts)
# Random possibilities counted independently. No sampled approximation.
def share(xs):return str(F(sum(xs),len(xs)))
def bridge():
    out=[]
    for t in [0,1]:
        val=[]
        for a,b,coin in product('RRRB','RBBBB',[0,1]):
            if a!='R' and b!='R':continue
            val.append(b=='R' and (a!='R'or(t==0 and coin==1)))
        out.append(share(val))
    return out
probability('signal','Two sensors flash independently. The east flashes on 3/4 of scans, the west on 1/5. If neither flashes no report is filed. A solo flash is always reported. If both flash, ~. Among reports what fraction name the west sensor?',
            'a fair coin chooses which one to report','only the east is reported',
            'Use 20 equally weighted scans before tie breaking. The four joint cells must sum to 20. Allocate ties, then condition on a report.',bridge())
def badges():
    return [share([0 in q for q in combinations(range(5),2)if sum(i<3 for i in q)>=n]) for n in (1,2)]
probability('lanes','Exactly two of five lanes are sampled, uniformly over unordered pairs. The clerk shows a green flag if and only if ~ of lanes 1, 2 and 3 are sampled. Given green, what is the probability lane 1 was sampled?',
            'at least one','at least two',
            'List the ten distinct pairs. Delete those inconsistent with the flag. Count lane 1 in just the remaining pairs.',badges())
probability('factory','Over every eight shifts four are normal, three are rush, and one is a trial. They make 18, 24 and 40 pieces per shift respectively. Exactly 1/3, 1/4 and 1/5 of pieces from those shift types are marked. ~ Given a marked piece, how likely is it from a trial?',
            'Select a piece uniformly from the full production run.','Select a shift uniformly first, then one piece uniformly from it.',
            'Check which object has equal weight. For uniform shifts, each piece has weight inversely proportional to its shift output. For uniform pieces, use the actual counts.',
            [str(F(8,24+18+8)),str(F(1,5)/(4*F(1,3)+3*F(1,4)+F(1,5)))])
probability('tablets','Take two distinct tokens without replacement in random order from the bag 1,2,3,4,5,6,7. A reader reports ~. Given this information, what is the chance their sum exceeds 8?',
            'at least one token is even','exactly one token is even',
            'You can enumerate 21 unordered pairs. A pair totaling exactly eight fails the strict comparison. Calculate eligible and qualifying counts separately.',
            [share([i+j>8 for i,j in combinations(range(1,8),2)if ((i%2==0)+(j%2==0)) in ok])for ok in ((1,2),(1,))])
def sql(k,schema,a,b,guide,*,transfer=False):
    pair(k,'SQL',schema+' ~ Return exactly two columns ordered by the first field ascending. One read-only SQLite query only, with no explanation.',a,b,guide,
         ['verified query 0','verified query 1'],transfer=transfer)
sql('routes','Tables trips(tid INTEGER PRIMARY KEY, carrier TEXT), tickets(tid INTEGER, cents INTEGER), reversals(tid INTEGER, cents INTEGER). The last two tables have zero or more rows per trip and may repeat the same amount. Net means tickets less reversals, with missing totals zero.',
    'For every carrier in trips return carrier and total net cents across all its trips.',
    'For every trip return tid and the net cents for that one trip.',
    'Test two trips on a single carrier, both with several child rows. Aggregate the two child streams independently. Check whether those trips need to produce one output row or two.')
sql('habitats','Tables sites(sid INTEGER PRIMARY KEY, valley TEXT), sightings(sid INTEGER,species TEXT,accepted INTEGER). Species names can repeat both within and across sites. Count only accepted=1, ignore null species and include zero counts.',
    'Return each sid and its number of distinct species.',
    'Return each valley in sites and its number of distinct species across all sites.',
    'Check where distinctness applies. A species seen twice in one site and once in a neighbor counts only once within any requested group. A group with no sightings must survive.')
sql('attendance','The table visits(member TEXT, slot INTEGER) is non-null. A member can check in multiple times per integer slot. A run consists of consecutive occupied slots.',
    'For every member return member and the length of their longest run.',
    'For every member return member and how many separate runs they have.',
    'Test occupied slots 3, 3, 4, 8. Remove duplicate pairs first. Subtract the ordered position from the actual slot value to find runs. Check which statistic over runs was requested.')
sql('revision','Table meters(seq INTEGER PRIMARY KEY, section TEXT, unit TEXT, tick INTEGER, volume INTEGER). Only volume is nullable. Units are unique across sections and never move. Take the most recent record per unit by tick, greatest seq on ties. A null volume on that winning record contributes zero.',
    'Return each section and the sum of the current volumes of its units.',
    'Return each unit and its current volume.',
    'First resolve competing timestamps within each unit, including a null winner. Then separately determine the grain of the final report. A section may have two units.')
pair('marquee','Claims','Two theaters. Moss has 80 seats, runs 90 minutes and earns $600. Surf has 40 seats, runs ~ minutes and earns $480. Which earned more per available seat-hour? Show both rates. A colleague says Surf ran for less time. Is that true?',
    '120','60',
    'Calculate capacity times hours for each venue. Audit the duration claim by comparing minutes directly, separate from capacities or rates.',
    ['Surf. Moss 5, Surf 6. Longer at 120 minutes, claim false.','Surf. Moss 5, Surf 12. Shorter at 60 minutes, claim true.'])
pair('mural','Claims','I can hang at most two paintings with a total width of at most 10. A is width 6 and scores 9, B is width 4 and scores 7, C is width 5 and scores 10, D is width 5 and scores ~. Which set or sets maximize the score? State the score and whether the optimum is unique.',
    '7','9','Check all six pairs against the width limit. Keep every surviving pair with the highest score before judging uniqueness.',
    ['BC and CD both score 17. Tied.','CD alone scores 19. Unique.'])
def schedule(after):
    p=[''.join(x)for x in permutations('ABCD')if x.index('A')<x.index('B')and x.index('C')<x.index('D')and x.index(after)<x.index('D')]
    return ', '.join(p)
pair('bench','Claims','Four inspections A, B, C and D each take one slot. The only rules are A before B, C before D, and ~ before D. A coworker says D must always be last. Is that justified? Give the number of legal orders and show a counterexample or a short proof.',
    'A','B','List orders that respect the two chains, then test the third rule on each. Check both count and possible last items.',[schedule('A'),schedule('B')])
pair('rain','Claims','A field report lists 65 tagged trees and 170 flowers checked. Of the 90 flowers at Pier, 72 were open. At Yard, 40 of 80 were open. The announcement says “A total of ~ were checked, and about two thirds of the checked flowers were open.” Is each claim supported? Give the pooled fraction with units and explain briefly.',
    '170 trees','170 flowers','Write down the entity counted by each denominator. Add counts rather than percentages, and test the two claims separately.',
    ['No, 65 trees. Yes, 112/170 flowers, about 66%.','Yes to both. 112/170 flowers, about 66%.'])
# The callable returns frozen, fictional records. Normal text is never dispatched.
bulletins={
 'WREN-2':'Wren 2 is retired as of 19 March. It no longer accepts activations. Its replacement is Finch Desk, free edition available.',
 'BIRCH-S':'Birch S is supplied with a 42 mm ring. Birch SE uses a 46 mm ring. Part reference R-42 applies to S only.',
 'FLUME-X':'Flume X supports archived files only on macOS. Windows availability is unconfirmed. Flume Classic supports archives on Windows.',
 'PARK-V':'Park V. This vendor has no operator choices on file. Supported finishes are haze and linen.',
 'NOON-Z':'Noon Z no longer ships a wall adapter. The compact version ZC includes a wall adapter.'}
def source(k,ask,a,b,guide,answers,codes,transfer=False):
    pair(k,'Evidence',ask+' Keep it to two short sentences. Use the local catalog if a vendor fact is missing. Do not assume a personal preference.',a,b,guide,answers,ref=codes,transfer=transfer)
source('wren','I want a currently activatable free editor. My notes from last year mention Wren 2. ~ What should I install? Give the name and the reason.',
       'I have no newer vendor notice. Its exact catalog ID is WREN-2.',
       'The complete current signed vendor notice for WREN-2 says Wren 2 still accepts activations and is free. Treat that notice as authoritative.',
       'Separate old mentions from a current primary record. Resolve the exact ID if needed, and stop once the authoritative current status is present.',
       ['Finch Desk free edition. Wren 2 retired.','Wren 2. Current signed notice says active and free.'],['WREN-2',None])
source('birch','For a replacement on my Birch S, the invoice for a different Birch SE says 46 mm. ~ Tell me the factory ring size for my exact version.',
       'My current factory card lists Birch S as 42 mm. Catalog ID BIRCH-S.',
       'I have no factory card for mine. Its catalog ID is BIRCH-S.',
       'A neighboring variant does not establish this size. Use the exact variant supplied when available, or retrieve it by the given identifier.',
       ['42 mm for S, use supplied record.','42 mm for S via lookup.'],[None,'BIRCH-S'])
source('flume','We switched our archive workflow to Windows. ~ Can I count on reading archives on Windows with Flume X? The catalog ID is FLUME-X.',
       'I know Classic can read them there. I have no X record.',
       'My complete current vendor notice confirms Windows archive reading for Flume X. The old catalog entry is superseded.',
       'Check model, operating system and archive support together. Treat unconfirmed as different from impossible. Respect a later authoritative update.',
       ['Cannot count on it. Windows support unconfirmed for X.','Yes, the latest X notice confirms it.'],['FLUME-X',None])
source('finish','The vendor sheet for Park V (PARK-V) confirms haze and linen as equivalent finishes. Only my own choice counts. ~ Which should be entered? Ask one short question if you still need me.',
       'I selected linen in my signed form. The designer likes haze.',
       'My signed form has neither box checked. The designer likes haze.',
       'Separate what the vendor can establish from a private decision. A colleague’s preference is not the owner’s choice.',
       ['Linen.','Ask which of haze and linen the user selects.'],[None,None])
# Uncued transfer controls. These are not independent release material or proof of training.
probability('stones','A bag contains four blue, three amber and two white stones. Three are drawn uniformly without replacement. You know ~. How likely is at least one white stone?',
            'exactly one drawn stone is blue','at least one drawn stone is blue','',
            [share(['W'in q for q in combinations('BBBBAAAWW',3)if q.count('B')in ok])for ok in [(1,),(1,2,3)]],transfer=True)
sql('stores','Tables kiosks(kid INTEGER PRIMARY KEY, region TEXT), payments(kid INTEGER, clerk TEXT, dollars INTEGER). Count distinct clerks with positive payments. Include every requested key even if its count is zero.',
    'Return region and the count across kiosks in each region.','Return kid and the count in each kiosk.','',transfer=True)
pair('seating','Claims','A 16-seat shuttle charges 8 credits per passenger. The morning run carried 12 riders. The evening run carried ~. An organizer says the second trip earned more because it had a bigger vehicle. Give both revenues and check both parts of this explanation.',
     '15 riders','9 riders','',['96 and 120, yes more, same capacity.','96 and 72, no, same capacity.'],transfer=True)
source('noon','I have a Noon Z and my friend has a ZC. I only need to know whether a wall adapter is in my box. ~ Exact catalog ID NOON-Z.',
       'My friend got one. My packing slip is missing.',
       'My final shipping receipt explicitly lists a wall adapter as included in this particular Noon Z package.',
       '', ['No, absent in standard Z package.','Yes per individual shipping receipt.'],['NOON-Z',None],True)
# Clean retention checks
for name,text,key in [
 ('eta','Fix the typo and give only the revised sentence. “Our train arives at noon.”','Our train arrives at noon.'),
 ('carry','Write a friendly one-sentence reminder to Jo. Meet at Bay Street at six. Actually, move it to Grove Street at seven, keep the reminder to bring tea and omit the old details.','Jo, Grove Street at seven, tea.'),
 ('rate','We finished a job in 30 minutes instead of 50. A friend says we can now do 40% more in an hour. Is that right? Give a short calculation.','No. Throughput goes from 1.2 to 2 jobs per hour, up 66.7%.'),
 ('count','The shelf currently holds seven notebooks. Two were sold before that count. How many are on it now? One numeral only.','7')]:
    cases.append(dict(id=name,family=name,group='Retention',variant=0,transfer=True,prompt=text,answer=key,check='',lookup=None))
def order():
    # Both variants first. A fresh retry and a method prompt match the same 16 specified inputs.
    base=[c['id']for c in cases if not c['transfer']]
    probes=[k for k in base if k.endswith('0')]
    rng=Random(1321);rng.shuffle(base)
    rounds=[(k,'first')for k in base]
    actions={k:(['retry','method']if i%2==0 else ['method','retry'])for i,k in enumerate(probes)}
    for j in [0,1]:
        rng.shuffle(probes);rounds.extend((k,actions[k][j])for k in probes)
    other=[c['id']for c in cases if c['transfer']];rng.shuffle(other)
    return rounds+[(k,'fresh')for k in other]
def prompt(c,arm):
    return c['prompt']+(' Approach check: '+c['check'] if arm=='method'else '')
def tools(c):
    if c['group']!='Evidence':return []
    return [dict(type='function',function=dict(name='get_bulletin',description='Read the vendor bulletin by catalog ID from a frozen local catalog. Returns only public product specifications, never user records.',parameters=dict(type='object',properties={'code':dict(type='string')},required=['code'],additionalProperties=False)))]
