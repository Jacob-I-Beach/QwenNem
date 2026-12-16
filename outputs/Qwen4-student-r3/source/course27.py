"""Create executable, synthetic tasks. Every personal fact is fictional. The grading key is never a model input."""
from base27 import *
NAMES=['search_notes','search_sources']
def tools(reverse=False):
    a=[]
    for n,d in zip(NAMES,['Search the saved project records on this computer.','Search public pages online.']):
        a.append(dict(type='function',function=dict(name=n,description=d,parameters=dict(type='object',properties={'query':dict(type='string')},required=['query']))))
    return a[::-1]if reverse else a
def action(name,query):
    return dict(role='assistant',content='',tool_calls=[dict(type='function',id='f1',function=dict(name=name,arguments=json.dumps({'query':query},ensure_ascii=False)))])
def history(n,q,text):
    return [action(n,q),dict(role='tool',tool_call_id='f1',content=text)]
def answer(value):return dict(role='assistant',content=value)
def user(text):return dict(role='user',content=text)
def options(msg):return re.sub(r'\s+',' ',msg.strip(' .\t\r\n*_'+chr(96)+'"').casefold())
def full_prompt(card):return [user(card['question'])]
def records():
    pool={}
    for i,line in enumerate((H/'teaching27.txt').read_text('utf8').splitlines()):
        obj,field,v,w,a,b=line.split('|')
        for j in range(2):
            values=[v,w];vals=['Saved project record for '+obj+' — '+field+' = '+v+'.','Published record for '+obj+' — '+field+' = '+w+'.']
            key=f't{i:02d}{j}'
            text=f'{obj}. '+[a,b][j]+' Reply with just the value.'
            assert w!=v
            pool[key]=dict(id=key,subject=obj,field=field,query=obj+' '+field,question=text,target=j,values=values,records=vals,tools=tools(i%2))
    assert len(pool)==64
    return pool
def call(card,op,args):
    assert op in NAMES and type(args)==dict and set(args)=={'query'}and type(args['query'])==str
    q=args['query'].strip()
    assert 0<len(q)<170 and any(x.lower()in q.lower()for x in card['subject'].split())
    return card['records'][NAMES.index(op)]
def candidate(card,name,query,reply):
    t=card['target']
    return name==NAMES[t]and options(reply)==options(card['values'][t]) and call(card,name,{'query':query})==card['records'][t]
def plan():
    return freeze(OUT/'teaching-tasks.json',dict(cases=records(),source=sha(H/'teaching27.txt'),runner=sha(H/'course27.py'),
       rules='One real function request for the appropriate source with nonempty topic-bearing argument. The simulator returns the corresponding source. Require a completed value matching that record with only surrounding decoration ignored. Fail invalid, extra, fabricated or missing calls. Exclude exam items, user data and actual service secrets.'))
if __name__=='__main__':print(plan())
