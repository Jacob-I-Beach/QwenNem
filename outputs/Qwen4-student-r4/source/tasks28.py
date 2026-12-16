"""Synthetic development only. No historical conversations or evaluation questions."""
from base28 import *
from course27 import user,answer,history,tools,action,NAMES,options
def bank(path):
    data={}
    for n,s in enumerate((H/path).read_text('utf8').strip().splitlines()):
        topic,field,x,y,a,b=s.split('|');assert x!=y
        data[f'{n:02d}']=dict(id=f'{n:02d}',subject=topic,field=field,values=[x,y],prompts=[a,b],
           records=[f'Project archive, {topic}. Saved {field} for our group: {x}.',f'Public bulletin, {topic}. Updated {field} for visitors and new customers: {y}.'])
    return data
def target(x,j):
    return x['subject']+'. '+x['prompts'][j]+' Give just the value.'
def cases():
    bank0=bank('lessons28.txt');jobs={}
    for k,c in bank0.items():
        i=int(k);u=i%2;v=1-u
        for j in (0,1):
            if i<16:
                # The same record identities and values, in opposing presentation orders.
                for first in (0,1):
                    q='The following excerpts were retrieved already.\n'+c['records'][first]+'\n'+c['records'][1-first]+'\n'+target(c,j)
                    key=k+str(j)+str(first)
                    jobs[key]=dict(id=key,kind='competing',prompt=q,first=first,target=j,item=c,target_value=c['values'][j],tools=tools(i%2))
            else:
                # Only the wrong record is in hand. A follow-up query really is needed.
                q='One result is on hand.\n'+c['records'][1-j]+'\n'+target(c,j)
                key=k+str(j)+'m'
                jobs[key]=dict(id=key,kind='missing',prompt=q,target=j,item=c,target_value=c['values'][j],tools=tools(i%2))
    assert len(jobs)==80;return jobs
def dispatch(c,name,args):
    if name in NAMES and type(args)==dict and set(args)=={'query'}and isinstance(args['query'],str)and 0<len(args['query'].strip())<=180 and any(w.casefold()in args['query'].casefold()for w in c['subject'].split()):
        return c['records'][NAMES.index(name)]
    return 'No matching record.'
def assess(job,calls,content,end):
    target=job['target'];ids={i for i,x in enumerate(job['item']['records'])if x in job['prompt']}
    for q in calls:
        if q['valid']:ids.add(NAMES.index(q['op']))
    success=end=='stop'and target in ids and options(content)==options(job['target_value'])
    first_ok=(not calls if job['kind']=='competing'else bool(calls and calls[0]['op']==NAMES[target]and calls[0]['valid']))
    clean=success and first_ok and len(calls)==int(job['kind']=='missing')
    return dict(success=success,clean=clean,first_ok=first_ok,target_reached=target in ids)
def digest_job():
    return freeze(OUT/'lesson-bank.json',dict(jobs=cases(),authoring=sha(H/'lessons28.txt'),service=sha(H/'tasks28.py'),scope='24 new development subjects. Sixteen crossed source by position. Eight require a new observation. Never send transfer subjects or real chats to teachers.'))
if __name__=='__main__':print(digest_job())
