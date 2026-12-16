"""R4 decision and handoff curriculum. No training on a teacher's private chain or an unexecuted call."""
from tasks28 import *
import runtime28 as native_run
from audition28 import models,root
def proposals():
    jobs=cases();summary=read(OUT/'teacher-results.json')['trials'];counts=collections.Counter();chosen={}
    for key,v in jobs.items():
        candidates=[]
        for tag,row in summary.items():
            q=read(root/row['model']/row['effort']/(key+'.json'))
            assert digest(enc(q))==next(z['hash']for z in row['rows']if z['id']==key)
            if not q['success']:continue
            if v['kind']=='competing':
                if not q['clean']:continue
                if options(v['target_value'])!=options(q['text']):continue
                candidates.append((tag,None))
            else:
                for act in q['actions']:
                    if act['op']!=NAMES[v['target']]or not act['valid']:continue
                    ask=act['query']
                    if not all(w.lower()in ask.lower()for w in v['item']['subject'].split()):continue
                    if any(w.lower() in ask.lower()for w in v['item']['values'])or re.search(r'[0-9<>]|http',ask):continue
                    if v['target']==0 and re.search(r'\b(online|public|visitors|new customers)\b',ask,re.I):continue
                    candidates.append((tag,ask))
        # Prefer less redundant views. Never admit a wrong-source demonstration as a desired action.
        candidates.sort(key=lambda x:(counts[x[0]],x[0]))
        if candidates:label,query=candidates[0]
        else:label,query='verified-reference',None
        counts[label]+=1
        chosen[key]=dict(author=label,query=query)
    return chosen
def pair(c,index,query,uid):
    op=NAMES[index];result=dispatch(c,op,{'query':query})
    assert result==c['records'][index]
    a=history(op,query,result);a[0]['tool_calls'][0]['id']=uid;a[1]['tool_call_id']=uid
    return a
def setup():
    jobs=cases();chosen=proposals();rows=[];meta=[];refs=bank('lessons28.txt')
    def add(key,category,msg,tt,omit,author,high=False):
        x=dict(id=key,messages=msg,tools=tt,handoff=high)
        actions=[z for z in msg if z['role']=='assistant']
        assert len(actions)>omit
        rows.append(x);meta.append(dict(id=key,group=category,author=author,omitted=omit,high=high,segments=len(actions)-omit,hash=digest(enc(x))))
    for k,w in jobs.items():
        i=int(k[:2]);j=w['target'];c=w['item'];p=chosen[k];last=answer(w['target_value'])
        if w['kind']=='competing':
            if (i+j)%2==0:
                add(k,'text conflict',[user(w['prompt']),last],[],0,p['author'])
            else:
                first=w['first'];q=c['subject']+' '+c['field']
                z=[user(target(c,j))]+pair(c,first,q,'r1')+pair(c,1-first,q,'r2')+[last]
                add(k,'tool conflict',z,w['tools'],2,p['author'])
        else:
            # Recover at the incorrect lookup, without reinforcing it.
            q=p['query']or(c['subject']+' '+c['field'])
            z=[user(target(c,j))]+pair(c,1-j,c['subject']+' '+c['field'],'r1')+pair(c,j,q,'r2')+[last]
            add(k,'recovery',z,w['tools'],1,p['author'])
    # Synthetic, concise progress statements describe completed milestones. The loss starts on the
    # closing delimiter and continues through actual action or handoff. Never predict the statement itself.
    for i,c in enumerate(refs.values()):
        j=(i//2)%2
        tt=tools(i%2)
        q=c['subject']+' '+c['field'];tool,receipt=pair(c,j,q,'r1')
        role=['project file','public notice'][j]
        final=answer(c['values'][j])
        if i<16:
            tool['content']='<think>The required source is the '+role+'.</think>'
            final['content']='<think>The requested field is in the returned record.</think>'+c['values'][j]
            add('h'+str(i),'handoff',[user(target(c,j)),tool,receipt,final],tt,0,'verified-reference',True)
        else:
            v=1-j
            add('s'+str(i),'switch',[user(target(c,j)),tool,receipt,final,user('Switch to this request. '+target(c,v))]+pair(c,v,q,'r2')+[answer(c['values'][v])],tt,0,'verified-reference')
    # Retain a narrow sample of earlier unambiguous actions and unrelated tasks.
    prior=read(PRE/'training.json')['rows']
    manifest={q['id']:q for q in read(OLD/'course-plan.json')['supervised']}
    for n in range(8):
        key=f't{n:02d}{n%2}'
        old=next(q for q in prior if q['id']==key);assert digest(enc(old['messages']))==manifest[key]['digest']
        add('a'+str(n),'replay',old['messages'],old['tools'],0,'R3 verified replay')
    for n in range(16):
        key='keep'+str(n)
        old=next(q for q in prior if q['id']==key);assert digest(enc(old['messages']))==manifest[key]['digest']
        add('k'+str(n),'retention',old['messages'],old['tools'],0,'R3 verified replay')
    assert len({x['id']for x in rows})==len(rows)==128
    dev=[];omits=[]
    for i,topic in enumerate(['Mango Field','Caramel Guide','Rock Street','Whistle Dome','Lane Seven','Fern Audio','Ivory Fuel','Marigold Team']):
        c=dict(subject=topic,field='code',values=['T'+str(713+i),'V'+str(217+i)],records=['Our signed order. Personal code T'+str(713+i)+'.','Website. New general code V'+str(217+i)+'.'])
        for j in (0,1):
            q=topic+' code'
            req=user(topic+'. '+['What is the code on the order we signed?','What is the new code displayed on the web?'][j]+' Value only.')
            order=i%2
            if i<4:
                parts=pair(c,order,q,'r1')+pair(c,1-order,q,'r2');omit=2
            else:
                parts=pair(c,j,q,'r1');omit=0
            dev.append(dict(id=f'd{i}{j}',messages=[req]+parts+[answer(c['values'][j])],tools=tools(i%2)))
            omits.append(omit)
    return dict(rows=rows,dev=dev),meta,omits
def prepare():
    data,meta,omits=setup()
    save(H/'training.json',data)
    return freeze(OUT/'training.json',dict(teachers=sha(OUT/'teacher-results.json'),script=sha(H/'mix28.py'),private_input_hash=sha(H/'training.json'),rows=meta,omit_dev=omits,
      sources=dict(collections.Counter(v['author']for v in meta)),groups=dict(collections.Counter(v['group']for v in meta)),
      rule='64 source conflicts in both orders, 16 recovery histories, 16 high-effort handoffs, 8 direction changes and 24 R3 controls. Decisions use verified canonical values. No model-generated reasoning or draft calls are supervision. DeepSeek supplies accepted decisions and selected actual queries. Do not interpret these as independent teacher comparisons.'))
def run():
    print('Course',prepare(),now(),flush=True)
    with native_run.st.reserve('training-states')as root0:
        train=read(H/'training.json');meta=read(OUT/'training.json')
        for tag,key in [('train','rows'),('dev','dev')]:
            receipt=native_run.capture(root0,tag,train[key])
            idx=base26.load(root0/tag/'index.jsonl')
            spans=[]
            for n,(row,requested)in enumerate(zip(idx,train[key],strict=True)):
                start=meta['rows'][n]['omitted']if tag=='train'else meta['omit_dev'][n]
                targets=row['spans'][start:]
                for a,b in targets:
                    if requested.get('handoff'):assert row['tokens'][a]==248069
                    else:assert row['tokens'][a-1]==248069
                    assert row['tokens'][b-1]==248046
                spans.append([b-a for a,b in targets])
            assert all(spans);save(OUT/(tag+'-states.json'),dict(receipt=receipt,lengths=spans,targets=sum(map(sum,spans))))
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(prepare())
