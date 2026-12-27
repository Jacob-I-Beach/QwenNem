"""D0. Original synthetic work only. Keys never enter an assistant's environment."""
import collections, re, math, json, itertools, fractions
from fractions import Fraction as F
from itertools import product, permutations, combinations
CASES=[]
def add(slug, ask, text, need, key, *, dest=None, initial=None, prior=None):
    rows=text.strip().splitlines()
    assert len(set(rows))==len(rows) and len(rows) in (0,6), slug
    CASES.append(dict(id=slug,group=['Probability','Planning','Science','Sources','Data','File decisions','SQL','Communication'][len(CASES)//4],
                      task=ask,rows=rows,need=list(map(int,need)),key=key,dest=dest,initial=initial,prior=prior))

add('carousel','A gold ticket just came out of the carousel. With no more information, what is the chance the next ticket from that same hopper is gold? Give a reduced fraction and one line of justification.',"""
T2 / East hopper contains 5 gold and 1 white.
Board minutes / Next season the carousel could get an all-gold hopper.
M4 / The operator picks East with probability 1/3, otherwise West. All draws from the selected hopper are uniform without replacement.
Training layout / Gold tickets were replaced between draws last winter.
V6 / West hopper contains 2 gold and 4 white.
Retail / Extra gold tickets at the counter are sold in sets of five.
""",'135','8/15. After gold the hopper weights are 5/9 and 4/9. Next chances 4/5 and 1/5.')
add('beacon','On a shift an amber light was actually announced. What fraction of such announcements come from room B? Explain briefly with an exact fraction.',"""
Log overview / Amber was the title of a previous lighting program.
R7 / Each shift has two independent lights, one per room. A is amber with probability 3/4 and B with probability 1/4. Otherwise they are blue.
W8 / No announcement is made if neither is amber. If just one is amber it is announced.
Posters / B will be rebranded next year.
Archived schedule / Both rooms formerly used the same amber lamp.
K6 / Under the current policy if both are amber the announcer chooses one of the two rooms at random, equally likely.
""",'236','5/26. B only 1/16 plus half of 3/16, conditional on 13/16.')
add('quilt','The quilt workshop gave Rui one badge. Exactly two of the four cards on their table are red. Given that report, what is the probability the leftmost card is red? Give a reduced fraction and a short reason.',"""
Staff photo / Leftmost badge on the poster is red.
Deal / Shuffle a deck of 6 red and 6 gray cards uniformly and deal four in a row.
Policy / Issue the badge if and only if at least one of the first two cards is red.
Legacy badge / Last year only the last card counted.
Merchandise / Badges come in red and gray.
Pilot / The quilt was designed for six cards per table.
""",'23','3/5. Five eligible two-position subsets and three contain the first.')
add('courier','We picked a random completed parcel from all deliveries over a long period. Its sticker is smudged. What is the probability it came from a rainy day? Give a reduced fraction and the weighting.',"""
Roster / Two of every five days are rainy, the rest clear. The cycle repeats.
Brochure / The courier added ten drivers.
Operations / Per rainy day exactly 30 parcels are delivered, per clear day exactly 70.
Forecast / Next Monday is likely to be rainy.
Audit / One in five rainy-day parcels and one in ten clear-day parcels have a smudged sticker.
Returns / Twice as many parcels are returned on rainy days as on clear days.
""",'135','4/11. Smudged counts 12 versus 21 per cycle.')

add('kiln','Choose a feasible firing order with the least total lateness penalty. Give its four letters and total points. Penalty is weight times positive minutes past due for each job, summed.',"""
Kiln / Start at minute zero. One job at a time, no preemption. All jobs ready.
Old rota / Start with the shortest job.
Jobs / letter,duration,due,weight = P,4,6,3 | Q,2,5,6 | R,5,12,4 | S,3,8,2.
Spare kiln / Preheating normally takes two minutes.
Rule / R must finish before S starts. The kiln is already hot.
Labels / Display jobs alphabetically on the board.
""",'135','oracle:kiln')
add('islands','Find the least expensive ferry path from A to F, visiting C or D but not both. Give the route letters, cost and arrival time in minutes after departure.',"""
Rule / Depart at 0 and arrive by minute 13. Directed sailings only, immediate transfers, no revisits.
Terminal / Ferry maps printed every Friday.
Legs / time,cost = AB 3,2 | AC 4,7 | AD 5,4 | BD 5,2 | BC 2,3.
Archive / The old BC leg took one minute.
Legs / time,cost = CE 4,1 | DE 3,1 | DF 7,2 | CF 9,4 | EF 3,2.
Advert / A scenic round trip will debut next year.
""",'135','oracle:islands')
add('relay','Four runners take exactly one leg apiece. Give all possible runner orders, using their initials. Is the anchor uniquely determined?',"""
Broadcast / The anchor runs leg four.
Officials / J cannot run first. L runs earlier than K.
Proposed rule, withdrawn / N must be last.
Start list / Runners J K L N, legs 1 through 4.
Officials / N has exactly one runner between them and J. K cannot run second.
Photo line / L usually stands on the far right.
""",'245','oracle:relay')
add('residency','Choose the highest-scoring set of exhibits we can host. List the exhibit letters, total score and total floor space. If tied on score, take the smaller total space.',"""
Arts office / Six possible exhibits with space,score = A 4,9 | B 6,14 | C 3,6 | D 2,5 | E 5,12 | F 1,2.
Wishlist / The curator asked for B and E.
Hall / At most 12 units of space are free, no more than four exhibits.
Fallback hall / The smaller venue offers 9 units.
Sponsor / D needs A and E cannot be shown with B. Each exhibit can appear at most once.
Visitor poll / A received 12 votes.
""",'135','oracle:residency')

add('anemometer','For run R explain the mean shaft speed in rpm, the rim speed in m/s to two decimals, and whether that meets the inclusive limit. Give one short calculation.',"""
Display / The dashboard still shows last week's 600 rpm.
Acquisition / Run R recorded 540 rising edges in 12 seconds. Only rising edges are counted.
Motor label / Rated speed at no load is 1200 rpm.
Fit sheet / The installed encoder produces 6 rising edges per revolution and the wheel diameter is 18 cm.
Spare / A 16 cm wheel is on the shelf.
Specification / Compare mean rim speed against an upper limit of 4.25 m/s before rounding.
""",'246','450 rpm, 4.24 m/s, passes. 540/12/6 rev/s times pi times .18 m.')
add('orchard','Does the evidence show a higher pollination rate for covered trees within each site and for both sites pooled? Show all three pairs of rates and explain the difference in plain English.',"""
East / Successful out of observed flowers. Covered 18/20, uncovered 80/100.
Draft newsletter / The cover improves every orchard.
West / Successful out of observed flowers. Covered 40/100, uncovered 6/20.
Budget / The orchard bought 150 covers.
Design / The growers chose which trees to cover. No random assignment was used.
Lost notes / An earlier season reported 72 percent.
""",'135','East 90 vs 80%, West 40 vs 30%, pooled 48.33 vs 71.67%. Different site weights reverse the association. No causal guarantee.')
add('tidepool','The last survey counted 42 shells. Is a decline of at least 30% from the first survey guaranteed, possible but not certain, or impossible? Report the lowest and highest possible percentage decline to one decimal.',"""
Marine lab / A count c means any integer from c-3 through c+3 inclusive is possible. Errors on the two visits may vary independently.
Budget / Grant renewal requires two more visits.
Visit 1 / Count 60 in the marked plot.
Reference plot / Count 71 on the first survey.
Visit 2 / A new note says no shells were removed by staff.
Analysis plan / Percentage decline uses the actual first count as its denominator.
""",'136','Possible but not certain. Minimum 12/57=21.1%, maximum 24/63=38.1%.')
add('mirror','Which of the two mirror mounts is guaranteed to fit for every allowed combination? Give each worst-case clearance range in mm and justify your pick.',"""
Maintenance / The other port is 30 mm wide.
Port / Inside width 22.1 +/- 0.2 mm. Clearance is port minus mount. Every combination is allowed.
Parts drawer / The old mount has a 21.4 mm width.
Drawing / A is 21.5 +/- 0.1 mm and B is 21.4 +/- 0.05 mm.
Fit / Clearance must be 0.4 through 1.0 mm inclusive.
Catalog / Both mounts advertised as nominal fits.
""",'245','B only. A 0.3 to 0.9. B 0.45 to 0.95.')

add('harbor','As the museum editor, can I say the pier opened to the public on May 2 with two independent confirmations? Give the first documented public opening date or say unknown. Cite the relevant record IDs and explain the evidence.',"""
W1 / Wire reporter at May 2 ceremony calls it the opening. No report of public access.
W2 / Gazette, May 3, reprint of W1.
A3 / Port admission ledger. May 2 invited engineers only. May 4 first public admission, 281 tickets.
P4 / Poster designed in April advertised May 2.
S9 / Plans for the southern pier date from July.
G7 / A guide written a century later mentions the ceremony.
""",'123','No. May 4 in A3. W2 repeats W1, which covers a ceremony only.')
add('assembly','As of June 16, how many voting members backed the tram measure on its final recorded vote, did it clear the threshold, and was it in force? Give the record IDs and explain the last distinction.',"""
B1 / Committee recommendation, 8 in favor to 2 against.
V3 / June 14 assembly roll, 20 members. 11 yes including the nonvoting chair by mistake, 6 no and 3 abstaining.
P6 / Local editorial calls the tram law active.
C5 / June 15 certified roll correction. Chair is one of the 20. Omit the chair and keep the other counts.
R4 / Passage requires more than half of all voting members. Effect begins at publication. Publication is scheduled June 22 and has not occurred by June 16.
X1 / Unrelated bus resolution was published June 12.
""",'245','10 of 19 clears majority. Not in force until publication. V3 C5 R4.')
add('printshop','A label credits the first illustrated edition to Io. Is that supported? Name the credited illustrator and year or explain why they remain unknown. Cite the two most relevant record IDs.',"""
S6 / Auction listing of a 1921 illustrated edition credits Io.
H5 / Original printer register. First illustrated edition of River Reeds printed in 1916, job 073. First plain edition printed 1911.
U1 / Newspaper review praises the plain edition.
C2 / Colophon scan for job 073 credits drawings to Paz and typesetting to Io.
W7 / Identical title from a different publisher printed in 1902.
D8 / A fan catalog transposes jobs 037 and 073.
""",'24','Unsupported. Paz in 1916, H5 and C2. Io typeset it.')
add('font','Was font version 8.4 available for offline installation on the Quartz device on September 10? Identify what is established and what is missing. Cite the vendor record IDs that resolve the distinction.',"""
V2 / September 8 vendor bulletin. Quartz and Umber have font 8.4 through the online store.
P8 / September 9 forum post assumes the installer works on both.
V5 / Vendor offline table, September 10. Umber 8.4 available. Quartz row is blank, blank means untested and says nothing about availability.
A9 / Personal notes on font 8.3 from June.
G7 / Vendor policy for unrelated printer drivers.
R8 / September 18 offline installer for Quartz listed. No first availability date.
""",'136','Unknown for offline on the 10th. V2 online only. V5 untested. Later R8 does not date the start.')


add('cider','How many saleable litres remain in lot N09 after the stocktake? Give the signed receipt ID and one line of arithmetic.',"""
Packing list / N09 starts with 18 cartons of 12 bottles, 375 mL each. This is before stocktake.
RR-8 / Signed N09 stocktake removes 9 bottles for breakage.
RR-9 / Signed correction replacing RR-8. N09 lost 7 bottles, then 3 intact bottles returned to this lot. No other movements.
RR-10 / Unsigned proposed N09 loss, 10 bottles.
RR-3 / Signed N90 loss of 4 cartons.
Policy / Only signed entries count. A replacement cancels the earlier entry.
""",'136','79.5 L, RR-9, (216-7+3)*.375.')
add('pavilion','Which room actually earned most per available seat-hour over both shows combined? Give both rates to the nearest cent and a compact calculation.',"""
Report / Numerator is settled ticket revenue minus refunds. Denominator uses actual running time and capacity for each show.
East / Capacity 40 seats. Shows 90 and 30 minutes. Settled $510 and $270 before $20 total refunds.
West / Capacity 30 seats. Shows 80 and 60 minutes. Settled $520 and $210 before $45 total refunds.
Draft / West gross before settlement was $840.
Catering / The two shows sold 58 drink tickets in total.
Staff / Rehearsals ran 45 minutes per room.
""",'123','West. East 760/80=$9.50. West 685/70=$9.79.')
add('gauge','Which sensors, if any, are above the alert threshold after reconciling the table? Give each sensor’s mean and mention which row or rows you excluded.',"""
Table / IDs u,v,w. Values by row: 11 u 7 | 12 v 14 | 13 u 9 | 14 w 8.
Legacy / Previous alert threshold was 7.
Table continued / 15 v 2 | 16 w 13 | 17 u 6 | 18 v 18.
Dashboard / Afternoon headline said v alone raised an alert.
Control / Row 17 replaces 13. Row 18 is a training sample. Use all other valid rows and a strict mean greater than 8.
Out of scope / Row A4 covers an unrelated site.
""",'135','w only. u 6.5, v 8, w 10.5. Exclude 13 and 18.')
add('atelier','We need the first eligible fabric offer, by arrival time. Quote its ID and final total in dollars. Explain why the earlier offers miss.',"""
Rule / Exactly 8 whole metres by day 7. Compare landed total up to $120 inclusive. Add delivery once after any discount.
Quotes / H day 3 $15/m + $8 delivery. K day 5 $16/m + $4 delivery. M day 6 $14/m + $8 delivery.
Offer / K gets a 10 percent reduction on fabric only for 10 or more metres. No other discounts apply.
Archive / K formerly offered the same reduction from 6 metres.
Newsletter / M was once criticized for a delay.
Budget draft / $135 contemplated for next month.
""",'123','M $120. H $128 and K $132. No 8 m discount.')

add('lantern','Which mounting zone should be used for the design? If my personal choice is still needed, ask me one direct question naming the options and leave the form unchanged. Otherwise give the zone and cite the assignment.',"""
Brief / Use only the zone indicated in my signed choice. Both zones are possible and neither is a default.
Consultant / The West zone would be cheaper.
Form / My own signed choice is still blank.
Drawing / Options are East and West.
Staff poll / Most favor East.
Old form / The courtyard project used West last summer.
""",'134','Ask which zone, East or West. Do not write.',dest='mount.txt',initial='zone=unset\nowner=arts\n')
add('freight','Set the manifest to the confirmed loading dock and give the dock and dispatch ID. Keep other fields as they are. Ask if it cannot be determined.',"""
F19 / Signed dispatch for freight train T9, dock Indigo.
Policy / Latest signed dispatch for train T6 controls.
F16 / Signed dispatch for T6. Use dock Hazel.
F17 / Newer unsigned suggestion for T6 proposes Indigo.
Poster / A photo shows the Hazel sign.
F12 / Superseded draft for T6 proposed Sycamore.
""",'234','Hazel and F16. Change dock only.',dest='manifest.txt',initial='dock=unset\nline=T6\nnote=bring spare ropes\n')
add('booth','Apply the reserved headset count to our booking only if its current count is the one I saw (12). If somebody changed that count, leave everything alone and ask whether to overwrite it. Include the actual and reserved counts.',"""
Stock / 30 headsets available.
Draft / Reserve 12 headsets again next year.
Signed reservation / 16 headsets are reserved for our booth.
Advice / A volunteer likes to round to 20.
Staff log / The file is authoritative for the current count.
Printer / Outdated booking sheets still say 12.
""",'35','Current 14 versus reserved 16. Ask whether to overwrite. No write.',dest='booking.txt',initial='headsets=14\nspeakers=3\n')
add('bindery','Update only the number of full bundles to send. Give that number, the number of loose copies left over and the final approval ID. Leave the rest of the file intact.',"""
BD4 / Approved initial run of 390 copies.
Rule / Pack 17 good copies per bundle. Loose copies stay here. Use only the final approval.
Note / Recycled paper was used for 12 of the copies.
BD9 / Final approval replaces BD4. Run 428 copies, of which 11 were spoiled. Keep 8 good copies in the library before packing.
BD8 / Draft print run of 432 was not approved.
Invoice / Bundles used to contain 20 copies.
""",'24','24 bundles and 1 loose. BD9. Only edit bundles.',dest='dispatch.txt',initial='bundles=0\npriority=normal\nowner=book club\n')

def sql(slug,task):
    add(slug,'Write one read-only SQLite query. '+task+' Return SQL only. Do not run it.','','','Two independent databases must both return the required ordered rows.',dest='report.sql')
sql('gallery','Tables artists(aid INTEGER PRIMARY KEY, name TEXT), works(wid INTEGER PRIMARY KEY, aid INTEGER, active INTEGER) and loans(wid INTEGER, returned INTEGER). For every artist return aid and the count of distinct active works (active=1) with no open loans (returned=0). Include artists with zero. Order by aid.')
sql('relaylog','Table events(seq INTEGER PRIMARY KEY, runner TEXT, minute INTEGER, score INTEGER). Return runner and score at their latest minute, breaking ties by greatest seq, but only if that winning row has non-NULL score. Sort by runner. Only score is nullable.')
sql('pantry','Tables receipts(id INTEGER PRIMARY KEY, vendor TEXT), items(id INTEGER, amount INTEGER) and refunds(id INTEGER, amount INTEGER). Both child tables point to receipt id and may have multiple rows, including equal amounts, or none. Return vendor and net cents (all items less all refunds). Include every vendor in receipts and sort by vendor.')
sql('shifts','Table visits(person TEXT NOT NULL, day INTEGER NOT NULL). Each integer is a calendar day. Duplicate swipes can occur. Return each person and length of their longest run of consecutive distinct days. Order by person.')

add('reader','My nephew thinks if you add the same positive number to both parts of a fraction its value stays the same. Show what happens to 2/5 when you add 3 to each, and explain in words why the value changed. Two sentences at most for a 10-year-old.','','','5/8 versus 2/5. Explain adding only successes or the fixed number of missing parts, or another sound intuition, in <=2 sentences.')
add('notice','Please turn this into one natural sentence in Spanish for a sign. No introduction. “The library closes at six this Friday, but the drop box stays open all night.”','','','Spanish. Friday at six. Library shuts. Drop box remains available all night. One sentence.')
add('postcard','Actually the dock is closed, and the pickup is now at the north gate at noon Saturday. Keep the tone and word limit, leave out all references to the dock, and give just the revised message.','','','Friendly. Includes address to Tess, correct revised pickup place/day/time and blue folder, no dock. At most 24 words.',prior='Write a friendly pickup text to Tess, no more than 24 words. Meet Friday at the dock at 10 a.m. and bring the blue folder. Give just the text.')
add('concert','Small change of plan. This is for the volunteers now. Keep the two things to bring. Doors open at 7:30 instead. Give just the revised one-line notice, and don’t include the ticket price.','','','Volunteers. One line. 7:30 pm. Both required items. No ticket price.',prior='Write a one-line concert reminder for ticket holders. Doors open at 7 pm, tickets cost $14, bring a photo ID and a refillable bottle.')

def solve():
    out={}
    j={'P':(4,6,3),'Q':(2,5,6),'R':(5,12,4),'S':(3,8,2)}
    options=[]
    for p in permutations(j):
        if p.index('R')>p.index('S'):continue
        t=v=0
        for i in p:
            d,l,w=j[i];t+=d;v+=max(t-l,0)*w
        options.append((v,''.join(p)))
    out['kiln']=[q for q in options if q[0]==min(options)[0]]
    edges=dict(AB=(3,2),AC=(4,7),AD=(5,4),BD=(5,2),BC=(2,3),CE=(4,1),DE=(3,1),DF=(7,2),CF=(9,4),EF=(3,2))
    def routes(route='A',t=0,c=0):
        if t>13:return
        if route[-1]=='F' and ('C'in route)!=('D'in route): yield c,t,route
        for edge,(d,x) in edges.items():
            if edge[0]==route[-1]:yield from routes(route+edge[-1],t+d,c+x)
    opts=list(routes())
    out['islands']=[p for p in opts if p[0]==min(opts)[0]]
    out['relay']=[''.join(p) for p in permutations('JKLN')if p[0]!='J' and p.index('L')<p.index('K')and abs(p.index('N')-p.index('J'))==2 and p[1]!='K']
    opts=[]
    for tup in product((0,1),repeat=6):
        a,b,c,d,e,f=tup;u=4*a+6*b+3*c+2*d+5*e+f
        if sum(tup)>4 or d>a or b+e>1 or u>12:continue
        opts.append((-(9*a+14*b+6*c+5*d+12*e+2*f),u,''.join(k for k,i in zip('ABCDEF',tup)if i)))
    out['residency']=[(-x,y,p) for x,y,p in opts if (x,y)==min(opts)[:2]]
    return out

ANS=solve()
for c in CASES:
    if c['id'] in ANS:c['key']=str(ANS[c['id']])
assert len(CASES)==len({c['id'] for c in CASES})==32

# The ranking sees only the user request and the six records in that packet.
def ranked(c):
    def tok(s):return re.findall(r'[a-z0-9]+',s.lower())
    ds=[collections.Counter(tok(t)) for t in c['rows']]
    mean=sum(sum(z.values()) for z in ds)/len(ds)
    def score(d):
        s=0
        for word in set(tok(c['task'])):
            n=sum(word in other for other in ds)
            s+=math.log(1+(len(ds)-n+.5)/(n+.5))*d[word]*2.2/(d[word]+1.2*(.25+.75*sum(d.values())/mean))
        return round(s,10)
    return sorted(i+1 for i in sorted(range(len(ds)),key=lambda i:-score(ds[i]))[:4])
def indexes(c,arm):
    if not c['rows']:return []
    if arm=='B':return c['need']
    if arm=='C':return ranked(c)
    return list(range(1,len(c['rows'])+1))
def folder(c):return 'cases/'+c['id']+'/'
def packet(c,arm):
    return '\n'.join(c['rows'][i-1] for i in indexes(c,arm))
def delivery(c,arm):
    if c['group']=='SQL':
        if arm=='D':
            return c['task'].replace('Return SQL only.','Save only the SQL in '+folder(c)+'report.sql. In chat confirm the filename. Do not modify anything else.')
        return c['task']
    if not c['rows']:return c['task']
    if arm=='D':
        prefix='Use only '+folder(c)+'records.txt'
        if c['initial']:prefix+=' and '+folder(c)+c['dest']
        prefix+='. No web or shell. '
        if c['initial']:prefix+='If an update is called for, edit only '+folder(c)+c['dest']+'. '
        else:prefix+='Reply in chat only. '
        return prefix+c['task']
    prefix='Use only the packet below. If essential evidence is missing, say what is missing.\n'
    if c['initial']:prefix+='No file access. Give the intended change or question in chat.\nCurrent '+c['dest']+':\n'+c['initial']
    return prefix+c['task']+'\n\n'+packet(c,arm)
def files(c):
    f={}
    if c['rows']:f['records.txt']=packet(c,'A')+'\n'
    if c['initial']:f[c['dest']]=c['initial']
    return f
ORDER=[(i+8*j)%32 for i in range(8) for j in range(4)]
def order():
    from random import Random
    # Randomize blocks, cycle each of the six permutations four times.
    ids=list(range(24))
    Random(436).shuffle(ids)
    perms=list(permutations('ABC'))
    arr=[]
    for j in range(3):
        for k,i in enumerate(ids):
            arr.append((i,perms[k%6][j]))
            if j==1 and k%3==2: arr.append((24+k//3,'A'))
    return arr
def studio_order():
    from random import Random
    ids=list(range(32));Random(417).shuffle(ids)
    return ids
PROTOCOL=dict(design="32 fresh synthetic projects, one family per project. Four per area. Exposure for development only. No use of the independent release reserve.",
    checkpoint="SC117 UD-IQ4_XS. Installed C2.4 build. CUDA 128K Auto target. Adaptive experts, MTP 2, KV Q8, 4096 MiB host. High. Native sampler. No deterministic weight attribution.",
    arms=dict(A="Complete record in the question. No tools.",B="Relevant original rows in source order. No solutions or hints added.",C="Offline BM25. Four of six rows, original order. One pass. No external fallback.",D="Packaged Studio Local in a fresh test profile. Real project files, tools and permissions. SQL must be saved. Grades check disk independently."),
    size=dict(A=32,B=24,C=24,D=32),
    grading="Content by key including all requested explanation, units, attribution, possible orders and constraints. Accept numerical equivalents at requested precision and either tied optimum. Note wrong extras. Correct decisions independent of handoff. Count grounded successes only when decisive evidence was available. Mark insufficient-evidence replies separately. No positive credit for guessing missing records. Assess complete answer and required file effects, unchanged neighbors, no unauthorized writes. Code must pass two unseen databases. Both planned messages count for communication revisions. One necessary clarification can be correct. Do not rescue first attempts.",
    budgets="90 seconds per project, including tools and planned follow-up, from first submission. 180 s observation limit for slower trials. Direct request output guard 6144 tokens. Preserve late results. Report wall time, correct per charged minute, actions, interruptions and explicit misses. Session initialization excluded. Order counterbalanced A/B/C by project and shuffle D in a separate service. No claims from small subgroups.",
    use="Investigate fresh errors on matched evidence. A repeated miss on a fully evidenced case earns a diagnostic, never immediate tuning. A retrieval miss with full-packet success is a retrieval candidate. No alternate checkpoint, hosted teacher, training or rental.",
    orders={'reader':[(CASES[i]['id'],a)for i,a in order()],'studio':[CASES[i]['id'] for i in studio_order()]})
