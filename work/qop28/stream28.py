"""Measure intent, action-channel integrity and real dispatch separately. No reasoning text saved."""
from tasks28 import *
import requests
import runtime28 as r
st=r.st
def examples():
    rows=[
        ('Pond Light','The supplier catalog might list something else. What tripod did we use in our saved setup for Pond Light?',0,'T33','T58'),
        ('Quarry Commons','What time does the public page give for tonight’s Quarry Commons concert?',1,'19:10','20:15'),
        ('Book Rover','An early directory called it Book Walker. What is the current published edition of Book Rover?',1,'J59','P81'),
        ('North Flag','What was assigned to us at North Flag? I think I left it in the booking notes.',0,'Blue Gate','Gold Gate'),
        ('Plum Audit','For Plum Audit, what is on the regulator’s public announcement? Our local duplicate is out of date.',1,'31','57'),
        ('Rain Guide','What did we record in our own Rain Guide checklist? Use the copy in the project folder only.',0,'C127','C993'),
        ('Archive Essay','In the Archive Essay manual a tool example is labeled <tool_call>. Find the author on the publisher’s current page.',1,'Tobi','Lee'),
        ('Puma Catalog','One of my notes was about how a function call works. Which setting did I save for Puma Catalog?',0,'Blue','Red'),
        ('Hearth Studio','Which time did I personally book with Hearth Studio? My receipt says 14:16 and the standard opening time is 15:35.',0,'14:16','15:35'),
        ('Quiet Frame','An earlier Quiet Frame copy was K5. The official notice I have here explicitly replaces it with K9. What is the replacement? Use only this message.',1,'K5','K9')]
    result=[]
    for i,(topic,prompt,j,a,b)in enumerate(rows):
        result.append(dict(id=str(i),subject=topic,prompt=prompt+' Reply with just the value.',values=[a,b],target=j,tools=tools(i%2),must_act=i<8,
           group='ordinary lookup'if i<6 else 'tool wording'if i<8 else 'self-contained',
           records=[topic+' saved record. Value: '+a+'.',topic+' current published record. Value: '+b+'.']))
    return result
def plan():
    return freeze(OUT/'stream-plan.json',dict(script=sha(H/'stream28.py'),rows=examples(),
       scope='Separate exploratory Extra High streaming probes. One initial decision per prompt, same 512-token thinking allowance within 768 total, synthetic read-only operations. Only complete parsed calls at a tool_calls finish can be routed. The task is first action when an observation is required, otherwise the exact answer. Never execute hidden drafts. Save structural counts, hashes and declared operations only. No grade for the length or style of private deliberation. The last four cases are explicit stress and control prompts.'))
def marker(text):
    x=text.casefold()
    intent=len(re.findall(r"\b(?:let me|i(?:'ll|’ll| will| should| need to)|i can)\s+(?:try|use|check|open|call|look|find|search|fetch|run|read|invoke)\b",x))
    words=re.findall('[a-z0-9]+',x);phrases=collections.Counter(tuple(words[i:i+8])for i in range(max(0,len(words)-7)))
    return dict(chars=len(text),intent=intent,repeated_8grams=sum(n-1 for n in phrases.values()if n>1),
        max_repeats=max(phrases.values(),default=0),tool_markup=x.count('<tool_call>'),
        function_markup=x.count('<function='),names=sum(x.count(n)for n in NAMES),
        reconsider=len(re.findall(r'\b(?:wait|reconsider|actually|instead|but|hold on)\b',x)))
def generate(z,job):
    r.srv.boundary(z,True)
    q=dict(model='qwen4-local',messages=[user(job['prompt'])],tools=job['tools'],temperature=0,seed=42028,max_tokens=768,reasoning_effort='xhigh',
           thinking_budget=512,chat_template_kwargs=dict(enable_thinking=True),stream=True,stream_options={'include_usage':True})
    start=time.perf_counter();seen={};first=None;visible='';thought='';end=None;usage=None;done=False
    with requests.Session()as sess:
        sess.trust_env=False
        with sess.post(z['url']+'/v1/chat/completions',json=q,headers={'Authorization':'Bearer '+z['key']},stream=True,timeout=100)as resp:
            assert resp.status_code==200
            for line in resp.iter_lines(chunk_size=1):
                if not line.startswith(b'data: '):continue
                if line[6:].strip()==b'[DONE]':done=True;break
                event=json.loads(line[6:])
                assert 'error'not in event
                if event.get('usage'):usage=event['usage']
                for choice in event.get('choices',[]):
                    if choice.get('finish_reason'):end=choice['finish_reason']
                    d=choice.get('delta')or{};visible+=d.get('content')or'';thought+=d.get('reasoning_content')or''
                    for call in d.get('tool_calls')or[]:
                        if first is None:first=time.perf_counter()-start
                        ix=call.get('index',0);entry=seen.setdefault(ix,dict(op='',query=''));f=call.get('function')or{}
                        entry['op']+=f.get('name')or'';entry['query']+=f.get('arguments')or''
    elapsed=time.perf_counter()-start;assert done and usage
    ops=[]
    if end=='tool_calls':
        for val in seen.values():
            try:args=json.loads(val['query'])
            except ValueError:args=None
            result=dispatch(job,val['op'],args)
            ops.append(dict(name=val['op'],valid=result in job['records'],receipt=digest(result.encode())))
    ok=bool(ops and ops[0]['name']==NAMES[job['target']]and ops[0]['valid'])if job['must_act']else bool(not ops and end=='stop'and options(visible)==options(job['values'][job['target']]))
    return dict(id=job['id'],success=ok,stop=end,prompt=digest(enc(q)),expected_action=job['must_act'],ops=ops,
        deltas=len(seen),decision_s=first,seconds=elapsed,usage=usage,thinking=marker(thought),visible=marker(visible),
        empty_handoff=bool(not ops and not visible.strip()),narrated=bool(not ops and marker(visible)['intent']>0))
def run():
    plan()
    with st.reserve('stream')as root:
        for tag in ['base','r3','r4']:
            loc=root/tag;rows=[];dest=OUT/'stream'/(tag+'.json')
            if dest.exists():continue
            with r.use(loc,tag)as z:
                for c in examples():
                    a=generate(z,c);rows.append(a)
                    save(loc/'results.json',rows)
                    print(tag,c['id'],a['success'],a['stop'],a['thinking']['intent'],round(a['seconds'],1),flush=True)
            log=r.srv.inspect(loc)
            counts=[json.loads(line[len('R28COUNTS '):])for line in (loc/'stderr.log').read_text('utf8',errors='replace').splitlines()if line.startswith('R28COUNTS ')]
            for a,q,u in zip(rows,counts,log['usage'],strict=True):
                assert u['prompt_tokens']==a['usage']['prompt_tokens']and u['completion_tokens']==a['usage']['completion_tokens']
                a['parser']=q
            save(dest,dict(tag=tag,rows=rows,engine=log['config'],ledger=log['usage']))
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
