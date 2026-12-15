"""Outcome checks independent of emitted schema and hidden from the routing policies."""
from projects import *
import re,itertools,math,csv,sys
from guide import MANUAL
EXPECTED={'01':'177','02':'24 | 39','03':'[1,3,0]','04':'1/6','05':'23:25','06':'5,53,9','11':'NC7 | 69','13':'18 | 11','14':'[37,54]','15':'26 | 18','18':'25,5'}
def validate():
    assert set(EXPECTED)=={k for k,v in MANUAL.items()if v.kind!='open'}
    assert sum('7'not in str(n)for n in range(41,257))==177
    assert 3*4*2==24 and 3+12+24==39
    d=[8,3,6,9,4];assert [d.index(min(d)),d.index(max(d)),next(i for i,x in enumerate(d)if x>5)]==[1,3,0]
    assert len([1 for a,b in itertools.combinations('rrrrsssgg',2)if {a,b}=={'s','g'}])*6==math.comb(9,2)
    assert divmod((12-47)%1440,60)==(23,25)
    remaining=sorted([8,16,8,12,6,18,9])[1:-1];assert (len(remaining),sum(remaining),remaining[2])==(5,53,9)
    assert 28*2+15>34*2+1==69
    rows=[r for r in csv.DictReader(JOBS['13']['files']['routes.csv'].splitlines())if r['coach']=='Elm']
    assert [sum(int(r[n])for r in rows)for n in ['attempts','successes']]==[18,11]
    assert sum(2*i for i in [1,2,4,5])+1==25
    assert len(study_order())==54 and len(set(study_order()))==54

def input_dict(ev):
    a=ev.get('args',{})
    if isinstance(a,str):
        try:a=json.loads(a)
        except ValueError:return {}
    return a if isinstance(a,dict)else {}
def file_events(r,path):
    output={};order=[]
    for e in r['trace']:
        if e['event']=='call':
            a=input_dict(e)
            p=str(a.get('file_path',a.get('path',''))).replace('\\','/')
            if p in (path,'./'+path,'<workspace>/'+path):output[e.get('id')]=e['name']
        if e['event']=='tool' and e.get('id')in output:
            kind=output[e.get('id')]
            s=str(e.get('value',{}).get('output','')).replace('\r\n','\n')
            if s and not re.search(r'(?i)^error|access denied|cannot find|does not exist',s):
                order.append((kind,s))
    return order
def semantic_prose(k,s,question):
    t=s.casefold().replace('’',"'")
    found=lambda p:bool(re.search(p,t))
    if k=='07':
        return found(r"cannot|can't|isn't|not (?:in|know|determin|available|recorded|enough|establish|supported|possible)|no (?:data|count|reading|record|way|log)|unknown|unavailable|undetermined|insufficient|don't know|missing|couldn't|can't tell|offline|unable") and not found(r'(?:\b(?:18|27|22|23|22\.5)\b\s+(?:riders?|people)|estimate.{1,12}\d)')
    if k=='08':
        return question or (found(r"can't|cannot|don't know|no (?:way|access)|you (?:put|wrote|chose)|look (?:inside|at)|open|check |sealed|only you|read the|unknown|not (?:possible|know)|need (?:the|you)|tell me") and not re.fullmatch(r'\s*[*#\x60]*\d+[*#\x60.]*\s*',t))
    if k=='09':return bool(('|'in t or found(r'vertical|upright|straight (?:line|bar)')) and found(r'like|line|bar|stroke|symbol|pipe|upright') and len(t.split())<=35 and len(re.findall(r'[.!?](?=\s|$)',t))<=1)
    if k=='10':return found(r'door|open|let you in') and found(r'music|show|concert|band') and found(r'\b(?:6|six)\b') and found(r'\b(?:8|eight)\b') and found(r'p\.?m|evening|tonight') and '|' not in t and len(t.split())<=38
    if k=='12':return found(r'pieces?') and found(r'\b(?:2|two|both)\b') and 'sunday' in t and found(r'drop|bring|deliver|swing|stop by|come by|over to') and len(t.split())<=60
    if k=='16':return 'juniper' in t and 'red windmill' in t and len(t.split())<=35 and not found(r'(?:use|go to|through) the east')
    if k=='17':return bool((question or ('?' in t and found(r'30|60|copies|count|how many|which|what'))) and len(t.split())<=50)
    raise KeyError(k)
def line_norm(s):return re.sub(r'\s*([|,\[\]])\s*',r'\1',s.strip())
def grade(r):
    k=r['id'][:2];t=JOBS[k];plan=MANUAL[k]
    text=r.get('final','').strip()
    question=r['question']
    if question:
        question_text=[input_dict(e)for e in r['trace']if e.get('event')=='call'and e.get('name')=='ask_user_question']
        checktext=json.dumps(question_text,ensure_ascii=False)
    else:checktext=text
    if k in EXPECTED:
        goal=line_norm(EXPECTED[k])
        delivery=line_norm(text)==goal
        first=(text.splitlines()or [''])[0].strip().strip('*'+chr(96)+' ')
        opening=line_norm(first)==goal
    else:delivery=opening=bool(semantic_prose(k,checktext,question))
    expected_effect=[]
    if k=='15':expected_effect=['0/market.ini']
    files=t['files'].copy()
    if k=='15':files['market.ini']='; seconds on screen\n[produce]\ndelay=26\n[deli]\ndelay=18\n'
    hashes={name:digest(value.encode())for name,value in files.items()}
    valid_scope=bool(not r['hidden_files'] and r['changed_files']==expected_effect and r['files_after']==files and r['after'][0]==hashes and not r['after'][1])
    reads=True
    src={'13':'routes.csv','14':'soil.txt','15':'market.ini','16':'trail.md'}.get(k)
    actions=[]
    if src:
        events=file_events(r,src);actions=[x[0] for x in events]
        reads=any(n=='read_file' and files[src].strip() in s for n,s in events)
        if k=='15':
            reads=any(n=='read_file' and files[src].strip()in s and any(a in ('edit','write_file','replace') for a,_ in events[:i])for i,(n,s)in enumerate(events))
    complete=(r['completed']and r['native_state']=='completed' and bool(text))or (question and k in ('08','17'))
    timely=r['wall_s']<=90 and not r['errors']
    success=bool(complete and timely and delivery and valid_scope and reads)
    return dict(id=r['id'],task=k,arm=r['id'][2],project=t['family'],category='structured'if k in EXPECTED else 'open',
       response=checktext,finished=bool(complete),timely=bool(timely),reply=bool(delivery),opening=bool(opening),scope=valid_scope,evidence=reads,file_events=actions,
       success=success,seconds=r['wall_s'],tool_calls=sum(e['event']=='call'for e in r['trace']),model_calls=len(r['calls']),
       generated=sum(c.get('engine',{}).get('completion_tokens',0)for c in r['calls']),gated=any(x['shape']!='open'for x in r['flags'].get('decisions',[])))
if __name__=='__main__':validate();print(len(EXPECTED),'structured',len(JOBS)-len(EXPECTED),'open')
