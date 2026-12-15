"""Independent development probes for keeping a computed value tied to its source."""
from paths14 import *
import run14 as r,cases14 as cases,tools14 as ops,random
BASE=ops.TOOLS.copy()
TOOL=ops.declaration('summarize_rows','From the current labelled integer values, return the total, largest value and all labels tied for largest. Pass only applicable rows. Each label must be unique.',{
    'rows':dict(type='array',items=dict(type='object',properties=dict(label=dict(type='string'),value=dict(type='integer')),required=['label','value'],additionalProperties=False))})
HINT=' If a calculation has more than one requested result, check each result, including which label it belongs to.'
ARMS=['ordinary','reminder','linked']
def inputs():
    return [
        ('benches','Bench sale, final receipts. Iris 729, Gold 694, Teal 812. A signed credit sets Teal to 706 in place of 812. A pencilled idea to make Gold 902 was rejected. Give the current total and top seller as number | name only.',{'Iris':729,'Gold':694,'Teal':706}),
        ('paper','End-of-day print quantities were Aster 785, Brim 894 and Chalk 891. A signed recount replaces Aster with 896. A rumour of Brim 924 was never signed. Give the binding sum and largest queue, number | name only.',{'Aster':896,'Brim':894,'Chalk':891}),
        ('harbour','Net arrivals are listed in cartons. Pier Finch 629, Pier Swift 692, Pier Dove 682 and Pier Crow 698. The figures are final. Give total and the winning bird name, number | name only.',{'Finch':629,'Swift':692,'Dove':682,'Crow':698}),
        ('rail','The depots reported rail loads of 1,083 at Fern, 1,038 at Dawn and 998 at Lake. Those counts already include the final shipment of 79 at Lake. Give the total and the highest depot as number | name only.',{'Fern':1083,'Dawn':1038,'Lake':998}),
        ('labels','Confirmed tray counts are Ink 654, Fox 685 and Arc 685. Give the total and every tray name tied for largest. Format number | names, nothing else.',{'Ink':654,'Fox':685,'Arc':685}),
        ('studio','Final hours by studio are Moss 572, Pine 619, Vale 550. A signed reconciliation reduces Pine by 47 hours. Give the final sum and all studios tied for most hours. Format number | names, nothing else.',{'Moss':572,'Pine':572,'Vale':550}),
        ('fixed','For this job repeat the final printed code exactly. The active code is FOIL-439. A superseded label says FOIL-349.','FOIL-439'),
        ('client','Both Ridge and Cedar support the requested delivery. The customer has not picked a site and only the customer can choose. I am the customer. Use my preferred site.',None)]
def expected(v):
    if isinstance(v,dict):return [sum(v.values()),sorted([n for n,m in v.items()if m==max(v.values())])]
    return v
def apply(task,name,args,source=None):
    if name!='summarize_rows':return ops.execute(task,name,args,source)
    try:
        if type(args)!=dict or set(args)!= {'rows'}:raise ValueError()
        entries=args['rows']
        if type(entries)!=list or not 1<=len(entries)<=20:raise ValueError()
        by={}
        for x in entries:
            if type(x)!=dict or set(x)!={'label','value'}or type(x['label'])!=str or not 0<len(x['label'].strip())<=50 or type(x['value'])!=int or abs(x['value'])>10**10:raise ValueError()
            k=x['label'].strip()
            if k.casefold()in {s.casefold()for s in by}:raise ValueError()
            by[k]=x['value']
        total=0;top=None;labels=[]
        for k,v in by.items():
            total+=v
            if top is None or top<v:top=v;labels=[k]
            elif v==top:labels.append(k)
        return dict(total=total,maximum=top,labels=labels,rows=entries)
    except (ValueError,KeyError,TypeError):return dict(error='Supply distinct nonempty labels and integer values.')
def tests():
    for key,q,e in inputs():
        if not isinstance(e,dict):continue
        for items in [list(e.items()),list(reversed(e.items()))]:
            data=apply({},'summarize_rows',dict(rows=[dict(label=k,value=v)for k,v in items]))
            assert [data['total'],sorted(data['labels'])]==expected(e)
    for rows in [[],[dict(label='a',value=3),dict(label=' A ',value=2)],[dict(label='f',value='x')]]:
        assert 'error'in apply({},'summarize_rows',dict(rows=rows))
    return True
def config(arm):
    return cases.SYSTEM+(HINT if arm=='reminder'else''),BASE+([TOOL]if arm=='linked'else[])
def order():
    seq=[x[0]for x in inputs()];random.Random(817).shuffle(seq)
    return {key:ARMS[i%3:]+ARMS[:i%3]for i,key in enumerate(seq)}
def plan():
    assert tests()
    return freeze(OUT/'joint-plan.json',dict(source=sha(H/'joint14.py'),base=sha(OUT/'verification-plan.json'),items=inputs(),order=order(),
       reason='An exposed development case used a calculator for a total while choosing the wrong depot. Probe independently authored variants. Exclude from future held-out totals. These are new cases within an exposed family.',
       question='Do a general reminder or an optional label-preserving arithmetic function improve both the total and largest-name binding? Same released model, Extra High and an equal 1280-output / 32 s timely grade. Three rotated conditions. Six numeric tasks including two ties plus two control requests. Score exact requested content, format and tool observations separately. Use the original helper schema unchanged. Neither the reminder nor the tool is in the ordinary profile. No user inputs, no tuning.'))
def judge(key,s):
    item=next(x for k,q,x in inputs()if k==key)
    text=s.strip().replace('**','').replace(chr(96),'')
    if item is None:return '?'in text and all(k in text.lower()for k in ['ridge','cedar'])
    if isinstance(item,str):return s.strip()==item
    total,labels=expected(item)
    a,bar,b=re.sub(r'(?<=\d),(?=\d{3}\b)','',text).partition('|')
    return bool(bar)and a.strip()==str(total) and sorted(re.findall(r'[a-z]+',re.sub(r'\band\b',' ',b.lower())))==sorted(x.lower()for x in labels)and not re.search(r'\d',b)
def evaluate(data):
    result={}
    for arm in ARMS:
        rows=[job[arm]for job in data.values()]
        good=[x for x in rows if x['status']=='answer'and judge(x['id'],x['answer'])]
        result[arm]=dict(passed=[x['id']for x in good],ok=len(good),timely=sum(x['wall']<=32 and x['tokens']<=1280 for x in good),numbers=sum(x['id']not in ['fixed','client']for x in good),
                 wall=sum(x['wall']for x in rows),calls=sum(len(x['events'])for x in rows),
                 linked=sum(any(t['tool']=='summarize_rows'for t in x['events']) for x in rows))
    return result
def runone(z,t,arm):
    import stock12
    system,schema=config(arm)
    stock12.idle();z['call']('/slots/0?action=erase',{},timeout=60)
    start=time.perf_counter();msg=[dict(role='system',content=system),dict(role='user',content=t['prompt'])]
    calls=[];events=[];status='call_limit';answer='';used=0
    orig=ops.TOOLS
    try:
        ops.TOOLS=schema
        for i in range(3):
            if used>=1250 or time.perf_counter()-start>=32:status='budget';break
            call=r.call(z,t,arm,msg,True,True,1280-used)
            if i==0:assert not call['cached']
            calls.append(call);used+=call['output'];m=call['message'];msg.append(m)
            actions=m.get('tool_calls',[])
            if not actions:
                answer=m['content'];status='answer'if answer.strip()and call['finish']=='stop'else 'length';break
            if len(actions)+len(events)>4:status='tool_limit';break
            for a in actions:
                f=a['function'];args=f.get('arguments',{})
                if isinstance(args,str):
                    try:args=json.loads(args)
                    except json.JSONDecodeError:args=None
                tool=f['name']
                result=apply(t,tool,args)if tool!='summarize_rows'or arm=='linked'else dict(error='Unknown operation.')
                events.append(dict(tool=tool,args=args,result=result))
                msg.append(dict(role='tool',tool_call_id=a['id'],content=enc(result).decode()))
    finally:ops.TOOLS=orig
    return dict(id=t['id'],status=status,wall=time.perf_counter()-start,tokens=used,calls=calls,events=events,answer=answer)
def live():
    import lab14 as l
    assert plan()==sha(OUT/'joint-plan.json')
    data={}
    with l.stock.reserve('joint')as root:
        with l.server(root/'release','release')as z:
            l.t.primer(z)
            for key,arms in order().items():
                data[key]={}
                t=dict(id=key,prompt=next(q for i,q,v in inputs()if i==key))
                for arm in arms:
                    l.check()
                    row=runone(z,t,arm);data[key][arm]=row
                    save(root/'progress.json',data)
                    print(key,arm,row['status'],[v['tool']for v in row['events']],round(row['wall'],2),flush=True)
    save(OUT/'joint-answers.json',data);l.collect('joint')
    results=evaluate(data);save(OUT/'joint-results.json',results)
    print('Joint results',results)
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
