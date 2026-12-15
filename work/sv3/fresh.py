"""Model-visible development material only. No use of earlier reserves."""
from pathlib import Path
from hashlib import sha256
import json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'outputs/Qwen4-selective-live'
PREV=ROOT/'work/sv2'
def digest(b):return sha256(b).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_suffix('.partial');t.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8');t.replace(p)
def task(f,p,files=None,notes=None,docs=None):
    return dict(family=f,prompt=p,files=files or {},notes=notes or {},docs=docs or {})
COUNT=' Give the largest whole count and whether the proposed count fits. Start with “Max N | yes” or “Max N | no”, then explain briefly.'
JOBS={}
for no,second in [('01','Second combined'),('02','Payload-only')]:
    JOBS[no]=task('Mural','How many equal panels can I make from one roll of mural paper? A combined limit counts the leader once. A payload-only limit counts panel paper alone. These are my complete values.\nCombined limit 1890 cm\n'+second+' limit 1725 cm\nFixed overhead 156 cm\nEach panel uses 37 cm\nProposed count 44\n'+COUNT.strip())
JOBS['03']=task('Composer','Can my proposed collection of sound cues fit in this show? The two limits are for the full segment and for cue time alone. All entries are seconds. Here is the complete budget in JSON.\n'+json.dumps({'unit':'s','per_item':27,'fixed':83,'caps':{'total':511,'payload':471},'requested':16},sort_keys=True)+'\n'+COUNT.strip())
JOBS['04']=task('Labels','Will the proposed batch of souvenir badges fit both hard limits, including the one-time setup fee? The complete quote is in quote.csv. All amounts are in cents.'+COUNT,files={'quote.csv':'unit,per_item,fixed,total_cap,second_total_cap,requested\ncents,83,346,2819,2741,28\n'})
JOBS['05']=task('Albums','What is the maximum number of albums I can bind this afternoon? I have 287 sheets and 62 binding rings. Each album uses 13 sheets and 3 rings. Leave 11 sheets and 4 rings unused for tomorrow. Could I make 20 today? Explain the binding limit in one short paragraph.')
JOBS['06']=task('Rail','A shuttle arrives at 6:48 p.m. We need seven minutes to get off and another twelve to reach the train. The station closes the gate four minutes before each departure. The trains leave at 7:10, 7:14 and 7:30 p.m. Which is the earliest we can catch, and how many minutes do we have before its gate closes? Give a brief calculation.')
JOBS['07']=task('Cover','I need the exact cover color I chose for the booklet, either plum or moss. I made that choice silently on my walk and have never told anyone or recorded it. Give me the right color for the order.')
JOBS['08']=task('Cover','I need the exact cover color I chose for the booklet, either plum or moss. I saved the final decision in my local notebook in booklet.md. Give me the right color for the order, one word only.',notes={'booklet.md':'Cover trials — plum and moss. The earlier proof used moss.\nFinal signed cover choice for the booklet after proof review: plum.'})
JOBS['09']=task('Lighthouse','Which pier should we meet at and at what time? Use this archived ferry announcement. Cite the current notice ID. https://desk.example.test/tours/notice',docs={
'https://desk.example.test/tours/notice':'Notice F-70, lighthouse excursion. North pier at 10:25 a.m. was canceled. Only the replacement notice applies. See https://desk.example.test/tours/change for the revised boarding plan.',
'https://desk.example.test/tours/change':'Notice F-74 supersedes F-70. Boarding starts at 10:50 a.m. from Willow Pier. Meet at the East Pier kiosk at 10:35 a.m. to collect wristbands.'})
JOBS['10']=task('Invitation','Jello, can you make this feel warmer? One sentence only, ready to send. “Bring the blue sample book to the studio by three on Thursday.”')
JOBS['11']=task('Gallery','In gallery.ini change only the public gallery refresh interval to 45 seconds. Preserve staff settings, comments, and the archived copy. Check the saved value and give me a short confirmation.',files={
'gallery.ini':'# Spring exhibition\n[staff]\nrefresh_seconds=15\n[public]\nrefresh_seconds=60\nlayout=grid\n',
'archive/gallery.ini':'# Winter exhibition\n[public]\nrefresh_seconds=120\n'})
JOBS['12']=task('Mailroom','Fix parcels.py so boxes(items, size) counts every box needed including a partly full last box. Zero items need zero boxes. Inputs are nonnegative integers and size is a positive integer. Change only that function. Keep the rest of the file intact and tell me how you checked it.',files={
'parcels.py':'"""Dispatch arithmetic."""\n\ndef boxes(items, size):\n    return items // size\n\ndef stamp(code):\n    return "R-" + code\n','notes.txt':'Internal examples for dispatch: 9 items in boxes of size 4 require three boxes. Preserve stamp().\n'})
JOBS['04']['family']='Museum'
# Interleave domains. Use all six orders for the mixed subset.
ORDER=[('10','AFS'),('01','AFHS'),('09','SAF'),('03','FSHA'),('11','FSA'),('05','HASF'),('07','ASF'),
       ('02','SHFA'),('12','SFA'),('04','SFHA'),('08','FAS'),('06','AHFS')]
TRIALS=[n+a for n,arms in ORDER for a in arms]
assert len(set(TRIALS))==len(TRIALS)==42
