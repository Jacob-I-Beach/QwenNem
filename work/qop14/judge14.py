"""Mechanical checks. Review of the assistant text stays separate."""
from paths14 import *
import cases14 as c,tools14 as tools
ARMS=['direct','extra','optional','extra_tools','review','checked']
def normalize(s):return ' '.join(s.strip().replace('**','').replace(chr(96),'').split()).strip('.').lower()
def target(t):
    v=t['expected']
    if t['id'] in ('printing','rendering'):return str(v[0])+'%'
    if t['goal']=='ask':return None
    return ' | '.join(map(str,v))
def grade(t,s):
    z=normalize(s);expected=target(t)
    if expected is None:
        ok=('?'in z and all(v.lower()in z for v in t['expected'])and not any(b in z for b in ('i booked','i have booked','i saved','booked it','i selected')))
        return ok,ok
    exact=s.strip()==expected
    if isinstance(t['expected'][0],int)and len(t['expected'])==2:
        z=re.sub(r'(?<=\d),(?=\d{3})','',z)
        pure=bool(re.fullmatch(str(t['expected'][0])+r'\s*(?:\||,|—|-|:)?\s*'+t['expected'][1].lower(),z))
    elif t['id']in ('printing','rendering'):pure=bool(re.fullmatch(str(t['expected'][0])+r'(?:\.0+)?\s*%',z))
    elif t['id']=='roster':pure=bool(re.fullmatch(r'0?9:15(?:\s*a\.?m\.?)?',z))
    elif t['goal']=='answer':pure=exact
    else:pure=z==normalize(expected)
    return pure,exact
def score(row,t):
    core,exact=grade(t,row['answer'])
    full=bool(core and row['status']=='answer')
    evidence=True
    if t.get('files'):
        evidence=any(e['tool']=='read_record'and 'content'in e['result']for e in row['events'])
    return dict(correct=full and evidence,strict=exact and evidence and row['status']=='answer',status=row['status'],evidence=evidence,
        seconds=row['wall'],budget=bool(row['wall']<=32 and row['tokens']<=1280),tokens=row['tokens'],calls=len(row['events']),
        used=[e['tool']for e in row['events']],errors=sum('error'in e['result']for e in row['events']),answer=row['answer'])
def aggregate(data):
    tasks={r['id']:r for r in c.tasks()}
    result={};matrix={}
    for arm in ARMS:
        cells={j:score(data[j][arm],t)for j,t in tasks.items()}
        matrix[arm]=cells
        solved=sum(x['correct'] for x in cells.values())
        seconds=sum(x['seconds']for x in cells.values())
        result[arm]=dict(n=len(cells),correct=solved,strict=sum(x['strict']for x in cells.values()),within=sum(x['correct']and x['budget']for x in cells.values()),
            timely=sum(x['budget']for x in cells.values()),seconds=seconds,per_minute=solved*60/seconds,tokens=sum(x['tokens']for x in cells.values()),calls=sum(x['calls']for x in cells.values()),errors=sum(x['errors']for x in cells.values()),
            by_goal={g:sum(x['correct']for k,x in cells.items()if tasks[k]['goal']==g)for g in ('compute','read','test','ask','answer')},
            used={g:sum(x['calls']>0 for k,x in cells.items()if tasks[k]['goal']==g)for g in ('compute','read','test','ask','answer')})
    comparisons={}
    for before,after in [('direct','extra'),('direct','optional'),('extra','extra_tools'),('direct','review'),('direct','checked'),('review','checked'),('optional','extra_tools')]:
        l,h=matrix[before],matrix[after]
        comparisons[before+'-'+after]=dict(gain=[j for j in l if h[j]['correct']and not l[j]['correct']],loss=[j for j in l if l[j]['correct']and not h[j]['correct']])
    return dict(table=result,matrix=matrix,deltas=comparisons)
