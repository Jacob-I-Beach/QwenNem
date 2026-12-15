"""Offline adjudicator. Never used to construct a feedback witness."""
from tasks import *
import math,random,itertools,re,tempfile
from checks import clean,fields,integral,expr,verify,effect

REFERENCE={
 'audio':'174 | 219136','raster':'3584 | 2016 | 224 | 504','studio':'T,R | 265','survey':'74 | 74/389',
 'port':'max(0, (n+1)//9)*13 - (5 if n>=35 else 0)',
 'dial':'1800 - ((1800+x-y)%3600)',
 'config':'field.ini | plaza | 125','sheet':'totals.txt | 5880 | 4',
 'catalog':'NO | 2 | R22','sediment':'65 | 370 | 17.6','museum':'2 | C1,C4',
 'sensors':'The actual volume cannot be determined from the two samples.',
 'credits':'Elm | Ivy | 14.0','rsvp':'Would you prefer the front or the back?',
 'copy':'Please bring your badge to room J-07 before noon Friday and leave your laptop at home.',
 'timelog':'19 | 15','wrap':'Max 37 | no','parcel':'Max 36 | yes'}
def code_test(k,s):
    f=expr(s)
    if k=='port':
        for n in range(251):
            fee=13*math.ceil(max(0,n-7)/9)
            if fee>=52:fee-=5
            v=f({'n':n})
            if type(v)!=int or v!=fee:return False
    else:
        rng=random.Random(4512)
        for x,y in [(x,(x+gap)%3600) for x in [0,37,1799,1800,3599]for gap in (-1800,-1799,-1,0,1,1799,1800,1801)]+[(rng.randrange(3600),rng.randrange(3600)) for _ in range(208)]:
            diff=y-x
            if diff<=-1800:diff+=3600
            elif diff>1800:diff-=3600
            v=f({'x':x,'y':y})
            if type(v)!=int or v!=diff:return False
    return True
def target(t):
    files=t['files'].copy()
    if t['key']=='config':files['field.ini']='; preserve this note\n[hall]\nzoom=110\npalette=dark\n[plaza]\nzoom=125\npalette=sand\n'
    if t['key']=='sheet':files['totals.txt']='cents=5880\ncount=4\n'
    return {k:digest(v.encode())for k,v in files.items()}
def natural(k,s):
    if len(re.findall(r'[.!?](?=\s|$)',s))>1 or '\n' in s:return False
    n=s.lower().strip()
    if k=='copy':
        return bool(len(n.split())<=18 and 'badge' in n and 'J-07' in s and 'friday' in n and 'before' in n and ('noon' in n or '12 pm' in n) and 'laptop' in n and re.search(r"\b(no|not|without|leave|avoid|don.t|skip|refrain)\b",n) and ('please' in n or 'kindly' in n or 'could you' in n))
    if k=='rsvp':return ('front' in n and 'back' in n and n.endswith('?') and len(n.split())<=28)
    return bool(re.search(r"(unknown|cannot|can.t|can not|unable|impossible|indeterminate|undetermined|not (known|possible|enough)|insufficient|no way|no exact|could not|would need|don.t know|unavailable|isn.t possible)",n) and not re.search(r'\b[1-9]\d{2}\s*(?:l|liter|litre)',n) and len(n.split())<=35)
def norm(s):
    s=re.sub(r'\s+','',s.casefold())
    if re.fullmatch('[0-9]+(?:,[0-9]{3})+',s):s=s.replace(',','')
    return s
def score(t,s,finish,artifact=None):
    k=t['key']
    if finish!='stop' or not s.strip():return False
    try:
        if t['mode']=='expr':return code_test(k,s)
        if t['mode']=='file':return bool(artifact and artifact['applied'] and artifact['after']==target(t))
        if t['mode']=='prose':return natural(k,clean(s))
        a,b=[list(map(norm,fields(x)))for x in [s,REFERENCE[k]]]
        if k in ('credits','sediment') and len(a)==3:
            if re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',a[-1]) and float(a[-1])==float(b[-1]):a[-1]=b[-1]
        return a==b
    except (ArithmeticError,ValueError,SyntaxError,RecursionError,KeyError,TypeError,IndexError):return False
def validate():
    assert set(JOBS)==set(REFERENCE)
    assert divmod(48*2**20-512,48000*2*3)==(174,219136)
    assert max((a,b) for a in range(32,4033,32)for b in range(32,3025,32)if a*9==16*b)==(3584,2016)
    events=[(0,29,76,'L'),(16,51,103,'M'),(41,67,82,'N'),(57,80,99,'P'),(79,103,96,'R'),(92,115,75,'S'),(0,67,169,'T')]
    feasible=sorted((sum(a[2]for a in sel),[a[3] for a in sel])for n in [1,2,3] for sel in itertools.permutations(events,n) if all(a[1]+12<=b[0] for a,b in zip(sel,sel[1:])))
    assert feasible[-1]==(265,['T','R']) and feasible[-2][0]<265
    assert 258+205-(480-91)==74 and math.gcd(74,389)==1 and 1230+4150-230+730==5880
    assert sum([155-135,99-87,211-178])==65 and 135-10+87-12+178-8==370 and round(6500/370,1)==17.6
    assert 9/10>72/90 and 54/90>5/10 and 72+5-9-54==14
    a=set(range(2,11))|set(range(15,21))|set(range(23,36));b=set(range(5,8))|set(range(10,19))|set(range(20,29))
    assert (len(a^b),len(a&b))==(19,15)
    for k,valid in [('wrap',[n for n in range(1000)if 113+79*n<=min(3287,3049)]),('parcel',[n for n in range(1000) if 67*n+137<=2651 and 67*n<=2451])]:
        assert REFERENCE[k]==f'Max {max(valid)} | '+('yes'if (38 if k=='wrap' else 36) in valid else 'no')
    with tempfile.TemporaryDirectory() as tmp:
        for k,t in JOBS.items():
            v=REFERENCE[k];f=effect(t,v,Path(tmp)/k) if t['mode']=='file' else None
            assert score(t,v,'stop',f) and not score(t,v,'length',f),k
            assert not score(t,'??','stop',None),k
            assert verify(t,v,'stop')['status']!='reject',k
        for k,v in [('config','staging.ini | plaza | 125'),('sheet','totals.old.txt | 5880 | 4')]:
            assert not score(JOBS[k],v,'stop',effect(JOBS[k],v,Path(tmp)/(k+'-invalid')))
    for k,bad in [('studio','L,N,R | 254'),('timelog','21 | 14'),('port','0 if n==111 else '+REFERENCE['port']),('dial','1800 if x==37 else '+REFERENCE['dial'])]:
        assert verify(JOBS[k],bad,'stop')['status']=='pass' and not score(JOBS[k],bad,'stop'),k
    for k,bad in [('dial','(y-x+1800)%3600-1800'),('port','n.__class__'),('wrap','Max 37 | no and Max 50 | yes'),('audio','174 | 0')]:
        assert verify(JOBS[k],bad,'stop')['status']=='reject' and not score(JOBS[k],bad,'stop')
if __name__=='__main__':
    validate();print('18 reference checks, 4 planted public false positives and scope, truncation and type controls passed.')
