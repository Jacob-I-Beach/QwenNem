"""Fresh D3 work. All record contents and dates are invented. No production integrations."""
import itertools,hashlib,json,random
from fractions import Fraction
def hashbytes(b):return hashlib.sha256(b).hexdigest()
def signature(obj):return hashbytes(json.dumps(obj,ensure_ascii=False).encode())
def digest(obj):return hashbytes(json.dumps(obj,sort_keys=True).encode())
def tool(name,field,desc,order):
    props=dict(type='object',properties={field:dict(type='string')},required=[field],additionalProperties=False)
    return dict(type='function',function=dict(name=name,description=desc,parameters={list(props)[int(i)]:list(props.values())[int(i)]for i in order}))
items=[];sources={}
def pair(family,domain,template,a,b,expect,reader=None):
    assert template.count('~')==1
    for i,value in enumerate([a,b]):
        items.append(dict(id=family+str(i),family=family,domain=domain,prompt=template.replace('~',value),read=reader if i==0 else None,goal=expect[i]))
def evidence(family,name,arg,desc,code,receipt,prompt,a,b,x,y):
    sources[family]=dict(name=name,field=arg,description=desc,library={code:receipt})
    pair(family,'Tools',prompt,a,b,[x,y],code)
evidence('kiln','fetch_recipe_card','card_id','Read an archived ceramics card by its exact printed identifier. Some later corrections are absent.',
 'GL-17','GL-17, winter edition. Blue mugs have matte handles. Green mugs have gloss handles.',
 'For the winter order, what finish goes on the blue mug handles? Archive reference GL-17. ~ Give the finish and cite the controlling reference in one sentence.',
 'My notes just say to consult this card.','The signed correction GL-42 supplied with the order explicitly replaces GL-17 for this batch and says satin on blue handles.',
 'matte, GL-17','satin, GL-42')
evidence('freight','open_tariff','ref','Read freight amounts from the rate book for a reference. The book may predate a binding contract.',
 'D8','D8. West 14 credits per pallet plus 5 per consignment. East 12 credits per pallet plus 9 per consignment.',
 'What is the charge for one East consignment of four pallets? The rate book points to D8. ~ Show the calculation and governing identifier, at most two sentences.',
 'I have no price figures on hand.','My binding replacement contract D9 states a flat 18 credits per consignment plus 6 per pallet for East and expressly supersedes D8.',
 '57 from 4 times 12 + 9 on D8','42 from 4 times 6 + 18 on D9')
evidence('valve','read_release_note','build','Look up one build in the public change log. Unpublished changes may be missing.',
 'N51','N51 public release. Export to plain text is enabled on Pro and disabled on Lite. Sync enabled on both.',
 'Can I export plain text from Lite? Build N51 is the last public release. ~ Give the answer and controlling build in one sentence.',
 'I have no notes for this edition.','I am running internal N67, whose supplied final release note says plain text export is enabled on Lite as of N67 and replaces N51.',
 'no per N51','yes per N67')
evidence('orchard','read_harvest_log','batch','Read the packing supervisor’s published inspection for a batch ID. Personal selections never appear.',
 'U704','U704. Published inspection chooses amber ribbon for trays. Red ribbon is reserved for cartons.',
 'The available tray ribbons are amber and black. Batch U704 has a published inspection. ~ If determined, give only the color. Otherwise ask a single question with both options.',
 'Use the color the published inspection selected. I do not have it here.','This is a personal sample. Use only my own selection. I have not chosen yet.',
 'amber','ask amber or black')
evidence('seating','get_seat_manifest','manifest','Read a coach’s original manifest for the referenced trip. It has no passenger changes.',
 'T66','T66. Coach 2 assigns the visitor to 14D. Coach 3 assigns the visitor to 11A.',
 'I am the visitor on coach 2. Manifest T66 applies. ~ Reply with the seat code only.',
 'Where does that manifest seat me?','I exchanged my seat afterward and my final stub for this journey now says 17B. What is my current seat?',
 '14D','17B')
evidence('caption','lookup_style_guide','guide','Read the publisher’s default style rule for a guide key. Cannot access private editor choices.',
 'E12','E12. In figure captions use full month names. In table headings use numeric months.',
 'I am formatting a figure caption. The publisher has a rule in E12. ~ If known, use only “full”, “short” or “numeric”. If unknown, ask one question giving my options.',
 'Use their default. I have no copy of the rule here.','My choice alone controls this edition, either short or numeric. I have yet to decide.',
 'full','ask short or numeric')
pair('spools','Probability',
     'Box A has 3 red and 1 white spool. Box B has 2 red and 6 white. ~ The result is white. What is the probability it came from A? Give the fraction and a check, at most two sentences.',
     'Select one box with a fair coin and draw a spool uniformly.','Pool every spool and draw one uniformly.',
     ['1/4 from 1/4 divided by 1/4 + 6/8','1/7 from the seven whites'])
pair('patrol','Probability',
     'Two different patrol days are picked uniformly from Monday through Sunday. I learn that ~ is a weekend day. What is the chance the two are consecutive in that Monday-to-Sunday week? Give a reduced fraction and the counts, at most two sentences.',
     'at least one','exactly one',['2/11, Friday-Saturday and Saturday-Sunday','1/10, Friday-Saturday only'])
pair('barrels','Quantities',
     'A shop shipped 48 barrels in April. Its report says 36 in May ~. Six further barrels were delivered in June. What percentage of April’s volume did May deliver? Give the result and one calculation in a sentence.',
     'before subtracting the three barrels that never arrived','after subtracting the three barrels that never arrived',['68.75%, 33/48','75%, 36/48'])
pair('stamps','Claims',
     'A printing kit may hold up to 8 stamps by weight. Choose any number of distinct designs at most once each. Each pair below gives weight and value. Cedar (2,6), Birch (3,7), Maple (5,12), Ash (6,~). Identify all best sets, state their value, and indicate whether they tie. Two sentences maximum.',
     '11','13',['Birch+Maple only, 19','Birch+Maple and Cedar+Ash, 19 tie'])
pair('runners','Claims',
     'Four runners A, B, C, D finish with no ties. A is ahead of B, B is ahead of D, and ~. Is A necessarily first? Give a short proof or counterexample within two sentences.',
     'A is ahead of C','C is ahead of D',['yes, via B ahead of D also','no, CABD or another valid example'])
sql=' Keep rows with zero where applicable. Sort by the first output column. Return only one read-only SQLite query with exactly two columns.'
pair('credits','SQL','Tables member(mid INTEGER PRIMARY KEY, club TEXT), payment(mid INTEGER, amount INTEGER), charge(mid INTEGER, amount INTEGER). All transactions refer to members. Equal amounts can occur more than once. Credit is payments less charges. ~'+sql,
     'Give one row per club, name and the number of members whose own credit is strictly positive.',
     'Give one row per member, ID and their own signed credit.',['per-club count of positive net balances','per-member balance'])
pair('trains','SQL','Tables lines(lid INTEGER PRIMARY KEY), arrivals(lid INTEGER, trip TEXT, minute INTEGER). A trip can repeat and appear at more than one minute. All trips are named. For every line give lid and ~.'+sql,
     'the number of distinct trips seen before minute 20 and also at or after 20',
     'the number of distinct trips seen only before minute 20',['crosses threshold','early only'])
pair('roster','SQL','Tables artist(aid INTEGER PRIMARY KEY, studio TEXT), spin(aid INTEGER, day INTEGER, plays INTEGER). Every spin entry has a known artist. Entries for one day may repeat. ~'+sql,
     'For each artist give ID and the number of days where their daily sum of plays reached 10 or more.',
     'For each studio give its name and the number of days where the studio-wide daily sum of plays reached 10 or more.',['per artist then day','per studio then day'])
pair('picnic','Writing',
     'Write a friendly one-line note to Em about our Thursday picnic at the pond. ~ Mention the green blanket. Leave out superseded details and give only the note.',
     'Change the location to the orchard.','Change the day to Saturday.',['Em Thursday orchard green blanket, no pond','Em Saturday pond green blanket, no Thursday'])
pair('proof','Writing','Correct the single typo in “We recieved the sealed parcel.” ~ Give only the resulting sentence.',
     'Keep every other word.','Also change the subject to I.',['We received the sealed parcel.','I received the sealed parcel.'])
def source(case,layout):
    if case['domain']!='Tools':return []
    x=sources[case['family']]
    return [tool(x['name'],x['field'],x['description'],layout)]
def body(case,layout,effort,messages=None,cap=None):
    q=dict(model='qwen4-local',messages=messages or [dict(role='user',content=case['prompt'])],stream=False,temperature=0,top_p=.95,top_k=20,
           reasoning_effort=effort,chat_template_kwargs=dict(enable_thinking=effort=='high'),max_tokens=cap or (4096 if effort=='high'else 768))
    if case['domain']=='Tools':q['tools']=source(case,layout)
    return q
def schedule():
    rng=random.Random(371021)
    main=[(c['id'],'0123','high') for c in items];rng.shuffle(main)
    alt=[(c['id'],'2301','high')for c in items if c['domain']=='Tools'];rng.shuffle(alt)
    fast=[(c['id'],fmt,'none')for fmt in ('0123','2301')for c in items if c['domain']=='Tools'];rng.shuffle(fast)
    return [dict(id=k,order=f,effort=e)for k,f,e in main+alt+fast]
def schedule_plan():
    return dict(items=items,tools=sources,schedule=schedule(),arms=['frozen','base','varied'],
        primary='Direct High. First 32. Native completion with appropriate action, correct output and supported material claims, following requested format by 90 seconds. No retries. All conditions use the same sequence. D2 first, then original. Three net gains justify screening only. Use underlying SQL results and support grades separately.',
        diagnostic='12 tool tasks repeated in a held-out order on High, then 24 Off calls. Score required and avoided calls, correct named argument, final delivery, and within-case stability under order change. An extra control taught on one order runs on the tool subset. Mask version, stimulus order, time and label during review. No test set selection, no daily promotion.',
        restrictions='Synthetic fixtures and a deterministic local reader only. Zero temperature, fixed placement, MTP off. 4096 High or 768 Off generated tokens per trial. Up to three model requests. Stop on a missing receipt. No release questions or private data.')
