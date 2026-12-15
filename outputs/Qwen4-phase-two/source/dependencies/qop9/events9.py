"""Observe the agent in test-only sessions through its event channel and stored transcript markers."""
from base9 import *
import queue,threading,requests,collections
import runner8
lab=runner8.lab
n=lab.n
def feed(f,sid,client,pipe,ready):
    obs=f.observer={'opened':False,'lines':0,'bad_lines':0,'lost':False,'events':[]}
    with requests.Session() as h:
        h.trust_env=False
        try:
            with h.get(f.url+'/session/'+sid+'/events',headers={'Authorization':'Bearer '+f.token,'X-Qwen-Client-Id':client,'Accept':'text/event-stream'},stream=True,timeout=(3,110)) as r:
                r.raise_for_status()
                obs['opened']=True;ready.set()
                for line in r.iter_lines(chunk_size=512):
                    if not line.startswith(b'data:'):continue
                    obs['lines']+=1
                    try:y=json.loads(line[5:])
                    except (ValueError,TypeError):obs['bad_lines']+=1;continue
                    pipe.put((time.monotonic(),y))
                obs['lost']=True
        except requests.RequestException as exc:
            obs['lost']=type(exc).__name__
def log_state(g):
    path=next(iter(g.f.home.glob('projects/*/chats/'+g.sid+'.jsonl')),None)
    if not path:return []
    out=[]
    try:
        lines=path.read_bytes().splitlines()
        for line in lines:
            try:x=json.loads(line)
            except (ValueError,TypeError):continue
            kind=x.get('type');sub=x.get('subtype')
            if sub=='turn_result' or kind in ('assistant','user'):
                out.append(dict(kind=kind,sub=sub,stamp=x.get('timestamp'),parts=[('thought'if z.get('thought')else 'answer'if isinstance(z.get('text'),str)else 'call' if 'functionCall'in z else 'tool' if 'functionResponse'in z else 'other') for z in n.nt.text_parts(x)]))
    except OSError:pass
    return out
def drain(g,pipe,pid):
    # Never click a permission here. Record a pending request for a question or other permission.
    obs=g.f.observer
    seq=obs['events'];reason=None;cards=[];start=g.start
    end=start+(90 if g.live else getattr(g,'demo_seconds',9))
    last_poll=0;counts=collections.Counter()
    lastgame=0;obs.update(first_answer=None,last_answer=None,completed=None,permissions=[],first_turn_result=None)
    while time.monotonic()<end and not g.errors:
        tm=time.monotonic()
        if tm-lastgame>.65 and g.live:
            if n.game():g.game=True;break
            lastgame=tm
        if tm-last_poll>.4:
            last_poll=tm
            if obs['first_turn_result'] is None and any(x['sub']=='turn_result' for x in log_state(g)):obs['first_turn_result']=lab.clock(g)
        try:arr,ev=pipe.get(timeout=.09)
        except queue.Empty:continue
        e=ev.get('type','');d=ev.get('data')or{};elapsed=round(arr-start,4)
        if not isinstance(d,dict):d={}
        p=ev.get('promptId')
        subtype=d.get('sessionUpdate')or d.get('type') or (d.get('update')or{}).get('sessionUpdate')if isinstance(d.get('update',{}),dict)else None
        key=e+('/'+str(subtype)[:45] if subtype else '')
        counts[key]+=1
        if counts[key]<=1 or e in ('turn_complete','permission_request','error'):seq.append(dict(event=key,at=elapsed,pid='match'if p==pid else 'other'if p else 'missing',fields=list(d)[:15]))
        if subtype=='agent_message_chunk':
            if obs['first_answer'] is None:obs['first_answer']=elapsed
            obs['last_answer']=elapsed
            up=d.get('update')or{};content=up.get('content')or{}
            if isinstance(content,dict):
                val=content.get('text')or''
                if isinstance(val,str) and val.strip():
                    textobs=obs.setdefault('text',[])
                    if not textobs or len(g.calls)!=textobs[-1]['round']:
                        textobs.append(dict(round=len(g.calls),at=elapsed,chars=0,fields=list(content)[:9]))
                    textobs[-1].update(last=elapsed,chars=textobs[-1]['chars']+len(val))
        if e=='permission_request':
            meta=d.get('toolCall',{}).get('_meta',{})
            label=meta.get('toolName','unknown')
            obs['permissions'].append(dict(at=elapsed,tool=label))
            if label=='ask_user_question'and meta.get('qwenInteractionKind')=='user_question':
                cards.append(dict(at=elapsed,questions=meta.get('qwenQuestions')or[],answered=False))
                reason='question'
            else:reason='permission'
            break
        if e=='turn_complete'and p in (pid,None):
            obs['completed']=elapsed;reason=d.get('stopReason','end_turn');break
    secs=lab.clock(g)
    obs.update(counts=dict(counts),before_cancel=log_state(g),measured=secs)
    if reason in (None,'question','permission'):
        g.cancel=True
        g.f.api('/session/'+g.sid+'/cancel','POST',{},g.client)
        if not reason:reason='error' if g.errors else 'deadline'
    return reason,secs,cards
def attach():
    orig=lab.turn
    lab.listener=feed;lab.drain=drain
    def turn(g,i,text,pipe):
        out=orig(g,i,text,pipe)
        o=g.f.observer.copy()
        o['after']=log_state(g)
        if o['first_turn_result']is None and any(v['sub']=='turn_result'for v in o['after']):o['turn_result_at_postcheck']=True
        out['channel']=o
        return out
    lab.turn=turn
def batch(folder,items,seq,live=False,limit=9):
    folder.mkdir(parents=True,exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=live;g.demo_seconds=limit;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for tag in seq:
                if live and (folder/(tag+'.json')).exists():continue
                if (H/'pause').exists():break
                if live:lab.b.old.check_resources()
                r=lab.session(g,tag,items[tag[:2]],folder)
                assert not r['errors'] and not r['game'],r['errors']
                t=r['events'][0]
                o=t['channel']
                print('channel',tag,o['first_answer'],o['last_answer'],o['completed'],o['permissions'],o['lost'],flush=True)
                if live:assert t['engine_events']==len(t['calls'])
        finally:g.shutdown();th.join(3)
    print('Batch closed',now(),flush=True)
