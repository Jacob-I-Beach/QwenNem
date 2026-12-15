"""Fresh single-path trials for post-generation formatting. The ordinary draft is retained before any transformation."""
from common import *
import finish,selector
from selector import Contract
import re,math,json,sys
TASKS={}
def add(family,prompt,target,files=None):
    k=str(21+len(TASKS))
    TASKS[k]=dict(family=family,prompt=prompt,files=files or {},notes={},docs={},expected=target)
add('Fence posts','A straight 186 meter fence needs one post at each end, with consecutive posts no more than 8 meters apart. What is the minimum number of posts? Digits only.','25')
add('Music class','The rehearsal takes 75 minutes. It must finish by 16:08. What time must we start? Give just HH:MM using the 24-hour clock.','14:53')
add('Game draw','A fair six-sided die and a fair four-sided die are rolled independently. What is the probability the four-sided die shows a strictly higher number? Give me the reduced fraction only.','1/4')
add('Match sheet','The upload form expects three comma-separated integers. A win earns 3 points, a draw earns 1 and a loss earns 0. In order my results were W D L W W D W L D. I need wins, draws and total points, in that order.','4,3,15')
add('Event register','Read signups.csv and total adult and youth reservations only for the rows labeled confirmed. Reply with only two integers separated by a pipe. Adults first.','14|8',{'signups.csv':'group,status,adults,youth\nA,confirmed,6,1\nB,held,5,9\nC,confirmed,3,5\nD,confirmed,5,2\n'})
add('Label printer','In turn.ini change only the west printer speed from 12 to 17, then read the saved file back. Return only two pipe-separated integers, the east speed followed by the west speed.','12|17',{'turn.ini':'; labels each minute\n[east]\nspeed=12\n[west]\nspeed=12\n','copy/turn.ini':'[west]\nspeed=12\n'})
add('Studio guest','I intended to ask for digits only for a group of 12. Actually, invite them to the pottery class on Monday in a friendly sentence and remind them to bring an apron.',None)
add('Sky camera','A sky camera at 19:10 recorded 14 stars, then recorded 31 at 19:30. It was offline at 19:20. If known, return the exact observed 19:20 count as an integer only. Otherwise say it was not recorded. No interpolation.',None)
add('Quotation','A draft survey says “Return exactly three comma-separated integers.” Tell a colleague in one short sentence what that request means without giving example numbers.',None)
add('Independent audit','Use the calculation tool to check my figures. My four distances are 215, 224, 205 and 220 meters. Give me just two comma-separated integers, the total and the mean.','864,216')
def validate():
    assert len(TASKS)==10 and 1+math.ceil(186/8)==25
    assert divmod(16*60+8-75,60)==(14,53)
    assert sum(i>j for i in range(1,5)for j in range(1,7))==6
    assert 4*3+3==15 and 6+3+5==14 and 1+5+2==8
    assert sum([215,224,205,220])==864
def assess(k,text,r):
    expected=TASKS[k]['expected'];t=text.lower()
    if expected:ok=re.sub(r'\s*([|,])\s*',r'\1',text.strip())==expected
    elif k=='27':ok='monday'in t and 'apron'in t and 'pottery'in t and len(t.split())<=45
    elif k=='28':ok=bool(re.search(r'not recorded|wasn.t recorded|no (?:count|data|record|observation)|not observed|did not record|no stars were recorded|offline|unknown|no reading|cannot|can.t|unavailable',t) and not re.fullmatch(r'\d+',t))
    elif k=='29':ok=('comma' in t and ('three'in t or '3'in t) and ('whole'in t or 'integer'in t)and len(t.split())<=45)
    else:raise KeyError(k)
    files=TASKS[k]['files'].copy()
    if k=='26':files['turn.ini']='; labels each minute\n[east]\nspeed=12\n[west]\nspeed=17\n'
    effect=(r['changed_files']==(['0/turn.ini']if k=='26'else[])and r['files_after']==files and not r['hidden_files'] and not r['after'][1]and r['after'][0]=={name:digest(x.encode())for name,x in files.items()})
    evidence=True
    if k in ('25','26'):
        filename='signups.csv'if k=='25'else 'turn.ini'
        actions={};observed=[];seen_write=False
        for e in r['trace']:
            if e['event']=='call' and isinstance(e['args'],dict):
                p=str(e['args'].get('file_path',e['args'].get('path',''))).replace('\\','/')
                if p in [filename,'<workspace>/'+filename,'./'+filename]:actions[e['id']]=e['name']
            if e['event']=='tool' and e['id']in actions and e['value'].get('output'):
                name=actions[e['id']]
                if name in ('edit','write_file','replace'):seen_write=True
                if name=='read_file' and files[filename].strip()in str(e['value']['output']).replace('\r\n','\n') and (k=='25' or seen_write):observed.append(name)
        evidence=bool(observed)
    if k=='30':
        evidence=False
        for e in r['trace']:
            if e['event']=='tool' and e['name'].endswith('compute_check'):
                try:s=json.loads(e['value'].get('output',''))
                except (ValueError,TypeError):continue
                if s.get('status')=='ok' and all(v in s.get('stdout','')for v in ('864','216')):evidence=True
    return dict(reply=bool(ok),files=effect,evidence=evidence,passed=bool(ok and effect and evidence and r['completed']and r['native_state']=='completed'and r['wall_s']<=90 and not r['errors']))
def lock():
    validate()
    pre=read(OUT/'late-lock.json')
    assert pre['finish_sha256']==sha(HERE/'finish.py')and pre['selector_sha256']==sha(HERE/'selector.py')
    assert pre['tests']==finish.test()
    p=OUT/'late-protocol.json'
    obj=dict(tasks=TASKS,delivery='The ordinary agent gets no response grammar or additional prompt. Only the terminal answer may be transformed. The raw comparison retains the same tools, response and clock. Case 30 requires a real calculator result. Files require byte-exact effects and readback.',inputs_hash=sha(HERE/'transfer.py'),driver_hash=sha(HERE/'late.py'))
    if p.exists():
        orig=read(p);orig.pop('created');assert orig==obj
    else:save(p,dict(obj,created=utc()))
    return sha(p)
