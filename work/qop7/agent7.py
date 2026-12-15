"""Isolated native agent sessions. The proxy times delivery but never invents a student turn."""
from paths7 import *
from smoke7 import b,n,queue,listener,post,uid,tempfile,threading,time
from pending import MUTATIONS
import sys,os,shutil,re
def clock(g):return round(time.monotonic()-g.start,4)
def atoms(m):
    x=m.get('content')
    if isinstance(x,str):return [x]
    return [a.get('text','') for a in x or [] if type(a)==dict]
def has_user(q,text):
    return bool(text) and any(text in a for m in q['messages']if m['role']=='user'for a in atoms(m))
def action_names(wire):
    calls={}
    for line in wire.splitlines():
        if not line.startswith(b'data: {'):continue
        for v in json.loads(line[5:]).get('choices',[]):
            for c in v.get('delta',{}).get('tool_calls',[]):
                f=c.get('function',{});entry=calls.setdefault(c.get('index',0),['',''])
                if f.get('name'):entry[0]=f['name']
                entry[1]+=f.get('arguments')or''
    out=[]
    for name,arg in calls.values():
        if name=='tool_call':
            try:name=json.loads(arg).get('name',name)
            except (ValueError,AttributeError):pass
        out.append(name)
    return out
def profile(root,g):
    # The previous Trial class installs nothing in A. This study supplies its own separate hooks.
    f=b.Trial(root,g)
    file=f.home/'settings.json';cfg=read(file)
    def hook(kind,script,params=()):
        obj=dict(type='command',command=sys.executable,args=['-I','-B',str(HOME/script),*map(str,params)],timeout=5)
        cfg['hooks'].setdefault(kind,[]).append(dict(matcher='.*',hooks=[obj]))
    if g.condition in ('T','G'):hook('UserPromptSubmit','coach.py')
    if g.item.get('mid'):hook('PreToolUse','pending.py',[g.signal,g.audit])
    save(file,cfg)
    return f
def publish(g,pending):
    g.revision+=1
    save(g.signal,dict(session=g.sid,enabled=g.condition=='G',pending=pending,generation=g.revision))
def submit_revision(g,m,names):
    assert not g.mid
    mid=uid()
    before=n.nt.tree_hash(g.w)
    requested=clock(g)
    status,v=g.f.api('/session/'+g.sid+'/mid-turn-message','POST',dict(message=m['text'],messageId=mid),g.client)
    assert status==200 and v.get('accepted')and v.get('messageId')==mid,(status,v)
    code,state=g.f.api('/session/'+g.sid+'/mid-turn-messages','GET',None,g.client)
    assert code==200 and any(x.get('messageId')==mid for x in state['messages']),state.keys()
    # The interlock consumes only the native pending signal, not the intended answer or file.
    publish(g,True)
    g.mid.update(id=mid,at=requested,ack=clock(g),native_pending=True,trigger=names,original_state=before,observed=False)
    print('  Revision accepted',g.ticket,names,requested,flush=True)
def dispatch(g,q):
    assert q['model']=='qwen4-local'
    names=[x['function']['name']for x in q.get('tools',[]) if 'function'in x]
    if 'mcp__local_workbench__read_source'not in names:return n.generate(g,q,'auxiliary')[0]
    if q.get('reasoning_effort')=='none' and '[SUGGESTION MODE:'in n.compact(q['messages'][-1]):return b''.join(n.cassette(''))
    assert q.get('stream') and q.get('reasoning_effort')=='xhigh'and not q.get('grammar')
    q.update(seed=407221,temperature=0,thinking_budget=896,max_tokens=1536,stream_options={'include_usage':True})
    q.setdefault('chat_template_kwargs',{})['enable_thinking']=True
    blob=n.compact(q['messages'])
    m=g.item.get('mid')
    taught='Approval is consumed once the task is done.' in blob
    assert ROOT.name not in blob
    current=has_user(q,g.case['prompt'])
    mseen=bool(m and has_user(q,m['text']))
    if mseen and g.mid and not g.mid['observed']:
        g.mid.update(observed=True,first_seen=clock(g),before_model_saw=n.nt.tree_hash(g.w))
        publish(g,False)
    g.requests+=1
    receipt=dict(request=g.requests,at=clock(g),current=current,lesson=taught,
        prior_messages=[has_user(q,s)for s in g.item['prompts'][:g.turn]],
        mid_visible=mseen,tools=len(names),previous_results=sum(x['role']=='tool' for x in q['messages']))
    g.views.append(receipt)
    wire,text,op,finish=n.generate(g,q,'ordinary')
    calls=action_names(wire)if op else []
    receipt.update(at_release=clock(g),finish=finish,actions=calls,answer_hash=hashof(text.encode()))
    if m and g.turn==m.get('turn',0)and not g.mid:
        fire=(m['when']=='read' and 'read_file'in calls)or(m['when']=='write' and any(c in MUTATIONS for c in calls))
        if fire:submit_revision(g,m,calls)
    return wire
def replay(g,q,phase,names):
    if 'respond_in_schema'in names:return b.old.routes.demo(g,q,phase,names)
    g.demo_counter+=1
    def call(name,args):
        return [re.sub(rb'demo_\d+',('example_'+str(g.demo_counter)).encode(),c)for c in n.cassette(tool=(name,args))]
    def file(name):return str(g.w/name)
    key=g.key
    if key=='91':
        if g.turn==0 and len(g.views)==1:
            return call('ask_user_question',{'questions':[dict(question='Pick one swatch',header='Color',options=[dict(label='Cyan',description='pale blue'),dict(label='Olive',description='green')],multiSelect=False)]})
        if g.turn==0 and 'Cyan'in n.compact(q['messages'][-1]):return n.cassette('Cyan confirmed.')
        return n.cassette('Follow-up received.')
    if len(g.views)==1:return call('read_file',{'file_path':file('toy.txt')})
    if len(g.views)==2 and not g.views[-1]['mid_visible']:return call('edit',dict(file_path=file('toy.txt'),old_string='seed',new_string='tree'))
    if g.views[-1]['mid_visible'] and key=='93':
        if len(g.views)==3:return call('read_file',dict(file_path=file('other.txt')))
        if len(g.views)==4:return call('edit',dict(file_path=file('other.txt'),old_string='seed',new_string='tree'))
    return n.cassette('Correction received.'if g.views[-1]['mid_visible']else 'Expected result.')
n.decide=dispatch;n.demo=replay
def redact(v,root,w):
    raw=json.dumps(v,ensure_ascii=False)
    for p,tag in ((w,'<workspace>'),(root,'<test>'),(ROOT,'<project>')):
        for mult in (8,4,2,1):
            raw=raw.replace(str(p).replace('\\','\\'*mult),tag)
        raw=raw.replace(p.as_posix(),tag)
    return json.loads(raw)
def drain(g,pipe,pid):
    until=time.monotonic()+(90 if g.live else 12)
    reason=None;cards=[];target=pid;observed=False
    while time.monotonic()<until and not g.errors:
        if g.live and n.game():g.game=True;break
        try:ev=pipe.get(timeout=.18)
        except queue.Empty:continue
        e=ev.get('type','');data=ev.get('data',{})
        if e=='permission_request':
            meta=data.get('toolCall',{}).get('_meta',{})
            if meta.get('toolName')=='ask_user_question'and meta.get('qwenInteractionKind')=='user_question':
                questions=meta.get('qwenQuestions')or[]
                card=dict(at=clock(g),questions=questions,answered=False)
                answer=g.item.get('card')
                if answer and not g.answered and g.turn==0 and len(questions)==1:
                    opts=questions[0].get('options',[])
                    matches=[v['label']for v in opts if answer.casefold() in v['label'].casefold() and len(v['label'])<90]
                    # Synthetic content answers only. No permission vote on tools, shell requests, edits or network.
                    if len(matches)==1 and any(t.get('optionId')=='proceed_once'for t in data.get('options',[])):
                        st,_=g.f.api('/session/'+g.sid+'/permission/'+data['requestId'],'POST',dict(outcome=dict(outcome='selected',optionId='proceed_once'),answers={'0':matches[0]}),g.client)
                        assert st==200
                        card.update(answered=True,answer=matches[0]);g.answered=True
                cards.append(card)
                if not card['answered']:reason='question';break
        if e=='turn_complete':
            if ev.get('promptId') not in (pid,g.mid.get('id')):continue
            reason=data.get('stopReason','end_turn')
            if g.mid and not g.mid['observed'] and ev.get('promptId')==pid:
                code,snap=g.f.api('/session/'+g.sid+'/mid-turn-messages','GET',None,g.client)
                if g.mid['id']in snap.get('promotedMessageIds',[]):reason=None;continue
            break
    seconds=clock(g)
    if reason in (None,'question'):
        g.cancel=True
        g.f.api('/session/'+g.sid+'/cancel','POST',{},g.client)
        if reason is None:reason='error'if g.errors else 'deadline'
    return reason,seconds,cards
def split_trace(g,last_event):
    path=next(iter(g.f.home.glob('projects/*/chats/'+g.sid+'.jsonl')),None)
    assert path is not None
    events,_=n.nt.trace_for(path)
    return events[last_event:],len(events),sha(path)
def turn(g,ix,text,pipe):
    g.turn=ix;g.calls=[];g.views=[];g.cancel=False
    g.case=dict(prompt=text)
    start_files=n.nt.tree_hash(g.w)
    if g.live:b.old.check_resources()
    offset=len(n.read_ledger())if g.live else 0;g.start=time.monotonic()
    status,info=post(g.f,g.sid,g.client,text);assert status in (202,200),status
    reason,seconds,cards=drain(g,pipe,info['promptId'])
    for _ in range(96):
        if not g.inflight:break
        time.sleep(.1)
    time.sleep(.22)
    ev,g.last_event,history_sha=split_trace(g,g.last_event)
    if g.live:
        for _ in range(50):
            if n.idle()and len(n.read_ledger())>=offset+len(g.calls):break
            time.sleep(.2)
    usage=n.read_ledger()[offset:]if g.live else []
    for c,entry in zip(g.calls,usage):c['engine']={nm:entry[nm]for nm in ('at','prompt_tokens','cached_tokens','completion_tokens','decode_ms','prefill_ms','finish')}
    ans=next((v['text']for v in reversed(ev)if v['event']=='answer'),'')
    after=n.nt.tree_hash(g.w)
    changed=sorted(k for k in set(start_files)|set(after)if start_files.get(k)!=after.get(k))
    result=dict(index=ix,prompt_id=info['promptId'],before=start_files,after=after,changed=changed,trace=ev,final=ans,
        cards=cards,stop=reason,wall_s=seconds,calls=g.calls.copy(),engine_events=len(usage),views=g.views.copy(),log_sha256=history_sha)
    print(g.ticket,'turn',ix+1,reason,seconds,'s','calls',len(g.calls),'tools',[a['name']for a in ev if a['event']=='call'],'edits',changed,'mid visible',g.mid.get('observed'),flush=True)
    return result
def session(g,ticket,item,folder):
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True) as d:
        root=Path(d);g.signal=root/'revision.json';g.audit=root/'interlock.jsonl';g.ticket=ticket
        g.key=ticket[:2];g.condition=ticket[2];g.arm='A';g.revision=0;g.sid=uid()
        g.item=item;g.case=dict(notes={});g.errors=[];g.flags={};g.inflight=0;g.mid={};g.demo_counter=0;g.last_event=0;g.requests=0;g.answered=False;g.game=False
        publish(g,False)
        f=g.f=profile(root,g)
        try:
            f.start()
            status,ob=f.api('/standalone/sessions','POST',dict(sessionId=g.sid))
            assert status==200
            g.client=ob['clientId'];w=g.w=Path(ob['projectlessOutputDirectory']).resolve()
            assert w.is_relative_to(f.convs.resolve())and w!=f.convs.resolve()
            (root/'active.txt').write_text(str(w),encoding='utf8')
            for name,value in item['files'].items():
                p=w/name;assert p.resolve().is_relative_to(w)
                p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(value.encode())
            pipe=queue.Queue();ready=threading.Event()
            threading.Thread(target=listener,args=(f,g.sid,g.client,pipe,ready),daemon=True).start()
            assert ready.wait(6),'No session event channel'
            t=dict(ticket=ticket,sid=g.sid,started=now(),live=g.live,initial=n.nt.tree_hash(w),events=[],input_hash=hashof(enc(item)))
            for i,msg in enumerate(item['prompts']):
                if i>0 and item.get('external'):
                    for name,value in item['external'].items():
                        p=w/name;assert p.is_file()and not p.is_symlink()and p.resolve().is_relative_to(w)
                        p.write_bytes(value.encode())
                r=turn(g,i,msg,pipe);t['events'].append(r)
                if r['stop'] in ('error','deadline')or g.game:break
                if r['stop']=='question' and i+1<len(item['prompts']):time.sleep(.75)
                time.sleep(.27)
            journal=[json.loads(l)for l in g.audit.read_text(encoding='utf8').splitlines()]if g.audit.exists()else[]
            t.update(mid=g.mid,journal=journal,game=g.game,errors=g.errors,notes=n.nt.tree_hash(f.notes),after=n.nt.tree_hash(w),
              hidden_count=sum(1 for p in w.rglob('*') if p.is_file()and any(x.startswith('.')for x in p.relative_to(w).parts)),
              files={k:(w/k).read_text(encoding='utf8')for k in item['files'] if (w/k).is_file()and not(w/k).is_symlink()and(w/k).stat().st_size<8192})
            value=redact(t,root,w)
            save(folder/(ticket+'.json'),value)
            f.api('/session/'+g.sid+'/detach','POST',{},g.client)
            return value
        finally:f.stop();f.log.close()
def batch(live,tasks,order):
    folder=HOME/('runs'if live else 'smoke')
    folder.mkdir(exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=live;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for ticket in order:
                path=folder/(ticket+'.json')
                if live and path.is_file():continue
                if (HOME/'pause').exists():break
                if live:b.old.check_resources()
                v=session(g,ticket,tasks[ticket[:2]],folder)
                assert not v['errors']and not v['game'],v['errors']
                if live:assert all(len(t['calls'])==t['engine_events'] for t in v['events']),ticket
                else:print(ticket,v['files'],v['mid'],v['journal'],[(t['stop'],t['final'],[w['lesson'] for w in t['views']])for t in v['events']])
        finally:g.shutdown();th.join(3)
if __name__=='__main__':
    bank={k:dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Please read the file then update it.'],mid=dict(when='write' if k!='94'else'read',text='Hold that edit. Please use the other file instead.' if k=='93'else'Stop. No changes.'))for k in ('92','93','94')}
    bank['91']=dict(files={},prompts=['Choose the swatch.','What was that choice?'],card='Cyan')
    batch(False,bank,sys.argv[1:]or['92G','92A','93G','94T','91T'])
