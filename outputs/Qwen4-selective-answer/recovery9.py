"""Recovery for single-turn, disposable Desktop research sessions. No extra generations or tool execution.
A stored result is a distinct delivery path. Never invent a native event or imply the UI rendered it.
"""
import hashlib,json,time,queue
def proof(rows,session,prompt,client):
    if not all(isinstance(z,str)and z for z in (session,prompt,client)):return None
    started=False;completed=None;last_text=None
    for r in rows:
        if not isinstance(r,dict)or r.get('sessionId')!=session:continue
        if r.get('type')=='user':
            started=r.get('daemonPromptId')==prompt
            completed=None;last_text=None
        elif r.get('type')=='assistant' and started:
            completed=None;last_text=None
            msg=r.get('message')or{}
            if not isinstance(msg,dict):continue
            parts=msg.get('parts')or(msg.get('content')or{}).get('parts')if isinstance(msg.get('content',{}),dict)else msg.get('parts')
            if not isinstance(parts,list)or any(not isinstance(q,dict)or 'functionCall'in q for q in parts):continue
            last_text=''.join(p['text']for p in parts if isinstance(p.get('text'),str)and not p.get('thought')).strip()
        elif r.get('subtype')=='turn_result' and started and r.get('type')=='system':
            p=r.get('systemPayload')or{}
            if not isinstance(p,dict)or p.get('promptId')!=prompt:continue
            completed=None
            if p.get('state')!='completed'or p.get('stopReason')!='end_turn'or p.get('originatorClientId')!=client:continue
            t=p.get('resultText')
            if not isinstance(t,str)or not last_text or not t.strip().endswith(last_text):continue
            completed=dict(session=session,prompt=prompt,state='completed',stop='end_turn',final_sha256=hashlib.sha256(last_text.encode()).hexdigest())
    return completed
def find(f,sid,pid,client):
    paths=list(f.home.glob('projects/*/chats/'+sid+'.jsonl'))
    if len(paths)!=1 or paths[0].is_symlink()or not paths[0].resolve().is_relative_to(f.home.resolve()):return None
    try:
        if paths[0].stat().st_size>8_000_000:return None
        with paths[0].open('rb')as data:return proof([json.loads(line)for line in data if line.strip()],sid,pid,client)
    except (ValueError,OSError,TypeError,AttributeError):return None
def drain(g,pipe,pid):
    """Use with events9.feed. Only a matching completed result can resolve a lost event stream."""
    from events9 import lab,n,log_state
    observer=g.f.observer
    observer.update(permissions=[],completed=None,stored_confirmation=None,channel='none',
                    first_turn_result=None,first_answer=None,last_answer=None,counts={})
    reason=None;cards=[];deadline=g.start+(90 if g.live else getattr(g,'demo_seconds',10))
    last_check=0;poll_game=0
    while time.monotonic()<deadline and not g.errors:
        tm=time.monotonic()
        if g.live and tm-poll_game>.65:
            poll_game=tm
            if n.game():g.game=True;break
        try:arrival,event=pipe.get(timeout=.09)
        except queue.Empty:
            if observer.get('lost') and tm-last_check>.15:
                last_check=tm
                receipt=find(g.f,g.sid,pid,g.client)
                if receipt:
                    observer.update(channel='saved_result',stored_confirmation=receipt,observed_at=lab.clock(g))
                    observer['first_turn_result']=observer['observed_at']
                    reason='end_turn';break
            continue
        kind=event.get('type');d=event.get('data')or{}
        if not isinstance(d,dict):continue
        observer['counts'][kind]=observer['counts'].get(kind,0)+1
        if (d.get('update')or{}).get('sessionUpdate')=='agent_message_chunk':
            content=d['update'].get('content')or{}
            if isinstance(content,dict)and (content.get('text')or'').strip():
                if observer['first_answer'] is None:observer['first_answer']=round(arrival-g.start,4)
                observer['last_answer']=round(arrival-g.start,4)
        if kind=='client_evicted':observer['lost']='client_evicted'
        event_pid=event.get('promptId')or d.get('promptId')
        if event_pid and event_pid!=pid:continue
        if kind=='permission_request':
            meta=(d.get('toolCall')or{}).get('_meta',{})
            observer['permissions'].append(dict(tool=meta.get('toolName'),at=lab.clock(g)))
            if meta.get('toolName')=='ask_user_question'and meta.get('qwenInteractionKind')=='user_question':
                reason='question';cards.append(dict(questions=meta.get('qwenQuestions')or[],at=lab.clock(g),answered=False))
            else:reason='permission'
            break
        if kind=='turn_error':reason='error';break
        if kind=='turn_complete'and event_pid==pid:
            reason=d.get('stopReason','end_turn')
            observer.update(completed=round(arrival-g.start,4),channel='event')
            break
    elapsed=lab.clock(g);observer.update(measured=elapsed,before_cancel=log_state(g))
    if reason in (None,'permission','question'):
        g.cancel=True
        g.f.api('/session/'+g.sid+'/cancel','POST',{},g.client)
        reason=reason or ('error'if g.errors else'deadline')
    return reason,elapsed,cards
def controls():
    import copy
    fixture=[dict(type='user',sessionId='s',daemonPromptId='p'),
         dict(type='assistant',sessionId='s',message=dict(parts=[dict(text='Done')])),
         dict(type='system',subtype='turn_result',sessionId='s',systemPayload=dict(promptId='p',originatorClientId='c',state='completed',stopReason='end_turn',resultText='Done'))]
    assert proof(fixture,'s','p','c')
    bad=[fixture[:2],fixture[1:],fixture+[dict(type='user',sessionId='s',daemonPromptId='later')]]
    for key,v in [('state','error'),('state','cancelled'),('stopReason','limit'),('resultText','Different'),('originatorClientId','wrong'),('promptId','wrong')]:
        x=copy.deepcopy(fixture);x[-1]['systemPayload'][key]=v;bad.append(x)
    x=copy.deepcopy(fixture);x[-1]['sessionId']='other';bad.append(x)
    x=copy.deepcopy(fixture);x[1]['message']['parts'][0]['thought']=True;bad.append(x)
    x=copy.deepcopy(fixture);x[1]['message']['parts'][0]['functionCall']={};bad.append(x)
    assert all(proof(r,'s','p','c')is None for r in bad)
    return len(bad)
def install():
    """Call after policy9.setup() in a new, single-turn native research driver."""
    import events9
    events9.lab.drain=drain
