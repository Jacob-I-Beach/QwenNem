"""Controlled verification study with native function calls. No private chats. No untrusted code execution."""
from paths14 import *
import cases14 as cases,tools14 as tools,judge14 as judge,random
NO='Check the draft against the original request once and return the requested final output only. Revise if needed.'
def base(t):
    return [dict(role='system',content=cases.SYSTEM),dict(role='user',content=t['prompt'])]
def order():
    rng=random.Random(352042);rows=cases.tasks()
    rng.shuffle(rows)
    out={}
    for t in rows:
        seq=judge.ARMS[:4]
        rng.shuffle(seq)
        others=['review','checked'];rng.shuffle(others)
        out[t['id']]=seq+others
    return out
def request(messages,xhigh,tool,remaining):
    p=dict(model='qwen4-local',temperature=0,seed=84751,stream=False,messages=messages,
        max_tokens=min(remaining,944 if xhigh else 256),reasoning_effort='xhigh' if xhigh else 'none',chat_template_kwargs=dict(enable_thinking=xhigh))
    if xhigh:p['thinking_budget']=max(1,min(760,p['max_tokens']-145))
    if tool:p.update(tools=tools.TOOLS,tool_choice='auto')
    return p
def plan():
    data=cases.tasks()
    assert __debug__ and cases.key_tests(data) and tools.tests(data)
    assert all(judge.grade(t,judge.target(t))[0] for t in data if t['goal']!='ask')
    return freeze(OUT/'verification-plan.json',dict(scripts={f:sha(H/f)for f in ['cases14.py','tools14.py','judge14.py','run14.py']},cases=data,system=cases.SYSTEM,tools=tools.TOOLS,order=order(),
       runtime=read(P/'screen-plan.json')['release'],goal='Compare matched fresh requests at the model server. Isolate new evidence from repeated inference. This is a local controlled tool surface, not the whole Desktop app. Keep the experimental memory build separate.',
       conditions='Direct and Extra High unaided, each again with native optional tools. Two branches start with the exact direct draft. Review once with no new observation or review once with one researcher-selected real tool result including possible distractors. Both branches use the direct answer unchanged for choice or literal requests. Synthetic source files accessible only to tools. No-tools jobs requiring a file are impossible to deliver and are separated. No credit for guessing without a read.',
       limits='32 s and 1280 aggregate completion tokens for the timed grade. Stop dispatching further calls once expired. Allow in-flight calls to return to measure any overrun. At most three calls per autonomous attempt, four tool operations. Short calls 256 tokens, xhigh calls 944 with a 760 thinking ceiling or lower when remaining budget requires it. Preserve emitted reasoning length only. Use no timeouts as zero cost. Each arm starts from an erased slot. For the two review paths include the cost of the exact shared draft plus re-ingestion of that draft and the whole new call. Preserve natural prefix reuse within a tool exchange. No hidden grader in model context.',
       scoring='Report grade by family, strict formatting, first pass, seconds, paired changes and executed tools. Mechanical grades normalize punctuation and some formatting but require the right values, questions and supported file observations. Review raw responses for false negatives separately. Count helpful abstentions where a no-tool arm had no access separately. Comparisons versus the authored helper measure potential with privileged tool selection, not learned ability. One synthetic sample, no new training or model changes.'))
def call(z,t,arm,msg,xhigh,access,remaining):
    import stock12 as stock
    stock.idle()
    q=request(msg,xhigh,access,remaining)
    start=time.perf_counter()
    r=z['call']('/v1/chat/completions',q,timeout=150)
    elapsed=time.perf_counter()-start
    raw=r['choices'][0];m=raw['message'];a=m.get('content')or''
    hidden=m.get('reasoning_content')or''
    assert '<think>'not in a and '</think>'not in a
    u=r['usage'];timings=r.get('timings',{})
    actions=m.get('tool_calls')or[]
    clean=dict(role='assistant',content=a)
    if actions:clean['tool_calls']=actions
    # Only visible content and native function calls are retained or fed back.
    return dict(request=digest(enc(q)),input=u['prompt_tokens'],output=u['completion_tokens'],finish=raw.get('finish_reason'),elapsed=elapsed,
                effort=q['reasoning_effort'],limit=q['max_tokens'],think_limit=q.get('thinking_budget'),reason_chars=len(hidden),message=clean,
                cached=timings.get('cache_n',u.get('prompt_tokens_details',{}).get('cached_tokens',0)),read_ms=timings.get('prompt_ms'),write_ms=timings.get('predicted_ms'))
def tool_event(t,name,arguments,source,actor):
    start=time.perf_counter()
    result=tools.execute(t,name,arguments,source)
    return dict(tool=name,args=arguments,result=result,by=actor,seconds=time.perf_counter()-start)
def feedback(t,draft,events):
    extra=NO
    if events:
        e=events[0];extra+='\nLocal check from '+e['tool']+'. Decide which results apply. '+enc(e['result']).decode()
    return base(t)+[dict(role='assistant',content=draft['answer']),dict(role='user',content=extra)]
def run_case(z,t,arm,src,draft=None):
    import stock12 as stock
    xhigh=arm in ('extra','extra_tools')
    enabled=arm in ('optional','extra_tools')
    review=arm in ('review','checked')
    msg=base(t);events=[];calls=[]
    paid=draft['wall']if review else 0
    tokens=draft['tokens']if review else 0
    if review and tools.guided(t)is None:return dict(draft,arm=arm,inherited=True,calls=[])
    stock.idle()
    z['call']('/slots/0?action=erase',{},timeout=60)
    started=time.perf_counter()
    if review:
        if arm=='checked':
            name,args=tools.guided(t)
            events.append(tool_event(t,name,args,src,'researcher'))
        msg=feedback(t,draft,events)
    answer='';status='call_limit'
    for i in range(3 if enabled else 1):
        if tokens>=1250 or paid+time.perf_counter()-started>=32:status='budget';break
        c=call(z,t,arm,msg,xhigh,enabled,1280-tokens)
        assert c['output']>0 and c['output']<=c['limit']+2
        if i==0:assert c['cached']==0,c['cached']
        calls.append(c);tokens+=c['output']
        m=c['message'];act=m.get('tool_calls',[])
        if not act:
            answer=m['content']
            status='answer'if answer.strip()and c['finish']=='stop'else 'length'if c['finish']=='length'else 'empty'
            break
        if not enabled or len(events)+len(act)>4:status='tool_limit';break
        msg.append(m)
        for a in act:
            f=a['function'];name=f['name']
            try:args=json.loads(f['arguments'])if isinstance(f['arguments'],str)else f['arguments']
            except (json.JSONDecodeError,KeyError):args=None
            ev=tool_event(t,name,args,src,'student');events.append(ev)
            msg.append(dict(role='tool',tool_call_id=a['id'],content=enc(ev['result']).decode()))
    return dict(id=t['id'],arm=arm,status=status,wall=paid+time.perf_counter()-started,tokens=tokens,calls=calls,answer=answer,
                events=events,inherited=False)
def live():
    import lab14 as l
    assert __debug__ and plan()==sha(OUT/'verification-plan.json')
    root=l.D/'judgment'
    assert not root.exists()
    tasks={r['id']:r for r in cases.tasks()}
    src=H/'public-fixtures'
    for j,t in tasks.items():
        for filename,text in t.get('files',{}).items():
            p=src/j/filename;p.parent.mkdir(exist_ok=True,parents=True)
            if not p.exists():p.write_bytes(text.encode())
            assert p.read_text(encoding='utf8')==text
    data={}
    with l.stock.reserve('judgment')as root:
        with l.server(root/'release','release')as z:
            l.t.primer(z)
            for job,arms in order().items():
                t=tasks[job];data[job]={}
                for arm in arms:
                    l.check()
                    result=run_case(z,t,arm,src,data[job].get('direct'))
                    data[job][arm]=result;save(root/'progress.json',data)
                    print(job,arm,result['status'],len(result['events']),result['tokens'],round(result['wall'],2),flush=True)
    pack=l.collect('judgment')
    response=[c for d in data.values()for a in d.values()for c in a['calls']]
    ledger=pack['conditions']['release']['ledger'][1:]
    for c,k in zip(response,ledger,strict=True):
        assert (c['input'],c['output'],c['cached'])==(k['prompt_tokens'],k['completion_tokens'],k['cached_tokens']),(c['cached'],k)
    save(OUT/'verification.json',data)
    result=judge.aggregate(data);save(OUT/'verification-results.json',result)
    print('Verified',len(response),'model rounds.',[(k,d['correct'],round(d['seconds'],1))for k,d in result['table'].items()])
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
