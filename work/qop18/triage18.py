"""Within the exposed development material compare more room, more reasoning and actual tools."""
from paths18 import *
import jobs18 as jobs,service18 as s,run18
KEYS={'71':'lighting','72':'rate','73':'meter'}
def chosen():
    return {k:next(t for t in jobs.items()if t['id']==v)for k,v in KEYS.items()}
def cases():
    return {k:dict(prompts=[t['messages'][0]['content']],files={})for k,t in chosen().items()}
def lock():
    return freeze(OUT/'triage-plan.json',dict(fixture=chosen(),source=sha(H/'triage18.py'),prior=sha(OUT/'work-plan.json'),tags=KEYS,
      reason='Open diagnostic decided after inspecting raw outputs, including a missed maximum and an incorrect multiplication. Use three concrete questions already in the short study. All become development material. Inferences are case-specific.',
      design='Use numerical preload and restoration per project. Contrast earlier raw 144 versus raw 1536 at native greedy temperature zero seed 84751 and no separate reasoning, then the same calls with Extra High and 896 thinking budget, then Extra High in the bundled Desktop agent with the same underlying user message and no initial files. Native agent adds system guide, session/tool context, model framing, seed 407221, tool history, and verification available. Clear slot at project start. Grade exact original handoff, visible claim and actual tool actions separately. No answer hints, skills or templates added. These three do not affect the eight-project score.',
      answers=['Four is feasible with 21 lights and five would take 26.','155 x 0.45 = 69.75.','The corrected mean is (292+310-12)/20=29.5 with C-428.']))
def raw(z,t,eff):
    s.boundary(z,True)
    q=dict(model='qwen4-local',temperature=0,seed=84751,max_tokens=1536,messages=t['messages'],stream=False,reasoning_effort=eff,
        chat_template_kwargs={'enable_thinking':eff=='xhigh'})
    if eff=='xhigh':q['thinking_budget']=896
    t0=time.perf_counter()
    v=z['call']('/v1/chat/completions',q,timeout=170);wall=time.perf_counter()-t0
    r=v['choices'][0];m=r['message'];y=m.get('content')or''
    assert not v['timings'].get('cache_n',0)and '<think>'not in y
    obs=dict(id=t['id'],effort=eff,raw_request=q,text=y,stop=r['finish_reason'],wall=wall,n=v['usage']['prompt_tokens'],out=v['usage']['completion_tokens'],
      separate_chars=len(m.get('reasoning_content')or''),sha=digest(y.encode()))
    obs['delivered']=jobs.grade(t,obs)
    return obs
def execute():
    import desktop18 as desk
    lock();desk.work=type('Fixtures',(),dict(cases=staticmethod(cases)))
    desk.run([('reset',list(KEYS),'D')])
    with s.st.reserve('triage')as root:
        folder=root/'extended'
        with run18.backend(folder,'reset')as z:
            rows=[]
            for k,t in chosen().items():
                for eff in (['none','xhigh']if k!='72'else['xhigh','none']):
                    v=raw(z,t,eff);rows.append(v)
                    save(folder/'visible.json',rows)
                    print('Isolate',k,eff,v['out'],v['stop'],v['delivered'],round(v['wall'],2),flush=True)
        record=s.inspect(folder);record['rows']=rows
        run18.sm.check(record)
        assert all(x['reset']['reset']for x in record['records'])
        save(OUT/'long-reply.json',record)
def grade():
    import grade18,audit18,compare18
    data=read(OUT/'long-reply.json');events=read(OUT/'desktop-D.json')
    nr,vs=compare18.details('reset');out={};j=0
    for k,t in chosen().items():
        a=grade18.scrub(read(H/'sessions'/(k+'D.json')))
        calls=audit18.stable_call(a)
        assert len(a['events'])==1 and not a['errors']and not a['game']
        for n,c in enumerate(calls):
            assert c['engine']==events['usage'][j]
            assert events['records'][j]['reset']['reset']==(n==0)
            j+=1
        dest=a['events'][0]
        direct={v['effort']:v for v in data['rows']if v['id']==t['id']}
        short=vs[t['id']][0]
        assert direct['none']['n']==short['n']
        text=dest['final'];done=dest['stop']=='end_turn'
        d=dict(text=text,stop='stop'if done else dest['stop'],wall=dest['wall_s'],out=sum(c['engine']['completion_tokens']for c in calls),id=t['id'],n=calls[0]['engine']['prompt_tokens'])
        d['tools']=[x['name']for x in dest['trace']if x['event']=='call']
        d['delivered']=jobs.grade(t,d) and not dest['changed'] and not a['notes'] and dest['wall_s']<=90.25
        short=dict(short,delivered=short['ok'])
        out[t['id']]=dict(short=short,wide=direct['none'],thinking=direct['xhigh'],desktop=d,
          same_visible_start=direct['none']['text'].startswith(short['text']),session=a)
    assert j==len(events['usage'])
    return out
if __name__=='__main__':
    print(lock())
    if '--live'in sys.argv:execute();save(OUT/'triage.json',grade())
