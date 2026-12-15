"""Run isolated Desktop sessions. Never access or attach to a daily session."""
import time,tempfile,uuid,threading,http.client,psutil,os
from datetime import datetime
from design import *
sys.path.insert(0,str(PRIOR))
import native_test as nt
nt.prepare_runtime=lambda:RUNTIME
def log(*v):
    print(datetime.now().isoformat(timespec='seconds'),*v,flush=True)
def elapsed(start):return round(time.monotonic()-start,3)
def game():return any((p.info.get("name") or "").casefold()=="rocketleague.exe" for p in psutil.process_iter(["name"]))

class Gateway(nt.Proxy):
    def scripted(self,req,tools):
        # Process-level smoke test, no local inference. Confirm the native MCP response reached the assistant.
        n='mcp__local_workbench__read_source'
        prior=[m for m in req['messages'] if m['role']=='tool']
        if not prior and n in tools:
            c={'index':0,'id':'test_626','type':'function','function':{'name':n,'arguments':json.dumps({'url':DOCS['G']['url'],'focus':'max_position_embeddings layer_types sliding_attention full_attention'})}}
            d={'role':'assistant','tool_calls':[c]};stop='tool_calls'
        else:
            d={'role':'assistant','content':'Observed.' if prior and '262144' in str(prior) else 'Missing.'};stop='stop'
        if not req.get('stream'):
            return self.respond(json.dumps({'model':'qwen4-local','choices':[{'index':0,'message':d,'finish_reason':stop}]}).encode())
        msg=''.join('data: '+json.dumps(dict(id='fake',created=1,model='qwen4-local',object='chat.completion.chunk',choices=[dict(index=0,delta=f,finish_reason=s)]))+'\n\n' for f,s in [(d,None),({},stop)])+'data: [DONE]\n\n'
        self.respond(msg.encode(),'text/event-stream')
    def do_POST(self):
        if self.path!='/v1/chat/completions':return self.respond(b'{}',status=404)
        q=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if q['model']!='qwen4-local':return self.respond(b'{}',status=400)
        g=self.server;fn=[t['function']['name'] for t in q.get('tools',[]) if 'function' in t]
        full='mcp__local_workbench__read_source' in fn
        effort=q.get('reasoning_effort')
        if full and effort!='xhigh':return self.respond(b'{"error":"effort mismatch"}',status=400)
        if full:
            q.update(temperature=0,seed=131412)
        if q.get("stream"):q["stream_options"]={"include_usage":True}
        payload=json.dumps(q,ensure_ascii=False,separators=(',',':')).encode()
        row={'sent_s':elapsed(g.start),'at':time.time(),'payload_hash':sha(payload),'full_catalog':full,'effort':effort,'names':fn,'usage':{},
             'tool_schema_hash':sha(json.dumps(q.get('tools',[]),sort_keys=True).encode()),'stream':q.get('stream')}
        g.calls.append(row)
        if full:
            # Hold local, private access to the same observed state for controlled replays. Discard assistant deliberation.
            snap=json.loads(payload)
            for m in snap['messages']:
                if m['role']=='assistant':
                    for k in ('reasoning_content','reasoning','thinking'):m.pop(k,None)
                    if isinstance(m.get('content'),str):m['content']=re.sub(r'<think>.*?</think>', '',m['content'],flags=re.S)
            save(g.private/('input-%02d.json'%len(g.calls)),snap)
        if not g.live:return self.scripted(q,fn)
        c=http.client.HTTPConnection("127.0.0.1",8097,timeout=250)
        try:
            c.request("POST","/v1/chat/completions",payload,{"Content-Type":"application/json"})
            r=c.getresponse();row['http']=r.status
            self.send_response(r.status);self.send_header("Content-Type",r.getheader("Content-Type","application/json"));self.send_header("Connection","close");self.end_headers()
            if not q.get('stream'):
                raw=r.read();self.wfile.write(raw);row['usage']=json.loads(raw).get('usage',{})
            else:
                for line in r:
                    self.wfile.write(line);self.wfile.flush()
                    if line.startswith(b'data: {'):
                        p=json.loads(line[5:])
                        if p.get('usage'):row['usage']=p['usage']
                        for choice in p.get('choices',[]):
                            d=choice.get('delta') or {}
                            if d.get('content') and 'text_at_s' not in row:row['text_at_s']=elapsed(g.start)
                            if d.get('tool_calls') and 'call_at_s' not in row:row['call_at_s']=elapsed(g.start)
                            if choice.get('finish_reason'):row['finish']=choice['finish_reason']
            row['complete']=True
        except (OSError,http.client.HTTPException):row['interrupted']=True
        finally:
            row['end_s']=elapsed(g.start);row['at_end']=time.time()
            c.close()
def engine_records():
    return [json.loads(l) for l in (TOOLS.parent/'state/usage.json').read_text(encoding='utf8').splitlines() if l.strip()]
def reconcile(g):
    usage=engine_records()[g.offset:]
    for c in g.calls:
        u=c['usage']
        candidates=[m for m in usage if m['model']=='qwen4-local' and c['at']-1.2<=m['at']<=c.get('at_end',time.time())+1.2
               and (m['prompt_tokens'],m['completion_tokens'])==(u.get('prompt_tokens'),u.get('completion_tokens'))]
        if len(candidates)==1:
            c['engine']={k:v for k,v in candidates[0].items() if k in ('at','model','decode_ms','prefill_ms','completion_tokens','prompt_tokens','cached_tokens','finish')}
    return len(usage)
def run_one(g,x,ident):
    d=x['family'];a=x['reader'];prompt=x['prompt']
    g.private=HERE/'captures'/ident;g.private.mkdir(parents=True,exist_ok=True)
    g.calls=[]
    with tempfile.TemporaryDirectory(dir=HERE,prefix='run-',ignore_cleanup_errors=True) as folder:
        root=Path(folder).resolve();f=nt.Daemon(root,g,'daily')
        try:
            settings=load(f.home/'settings.json')
            settings["model"].update(name='qwen4-local',baseUrl=f.model_url,reasoningEffort='xhigh')
            svc=settings['mcpServers']['local_workbench']
            svc['args']=['-I','-B',str(HERE/'sources.py'),d,a]
            assert 'qwen-desktop-profile' not in json.dumps(settings)
            save(f.home/'settings.json',settings)
            f.start()
            sid=str(uuid.uuid4())
            code,m=f.api('/standalone/sessions','POST',{'sessionId':sid});assert code==200
            client=m['clientId'];w=Path(m['projectlessOutputDirectory']).resolve();assert w.is_relative_to(f.convs)
            (root/'active.txt').write_text(str(w),encoding='utf8')
            before=nt.tree_hash(w)
            if g.live:
                if game() or nt.environment_at_boundary()['ordinary_model_busy']:raise RuntimeError('Other activity. No submission.')
                g.offset=len(engine_records())
            g.start=time.monotonic();launched=time.time()
            log(ident,'submit',d,x['state'],a)
            code,_=f.api('/session/'+sid+'/prompt','POST',{'prompt':[{'type':'text','text':prompt}],'promptId':str(uuid.uuid4()),'_meta':{'qwen.submittedPrompt':prompt}},client)
            assert code in (200,202)
            path=None;events=[];done=False;asked=False;collision=False;prev=0;times=[]
            while elapsed(g.start)<(240 if g.live else 35):
                if path is None:path=next(iter(f.home.glob('projects/*/chats/'+sid+'.jsonl')),None)
                events,done=nt.trace_for(path)
                if elapsed(g.start)-prev>2:
                    prev=elapsed(g.start)
                    if g.live:collision|=game()
                if len(events)>len(times):
                    for e in events[len(times):]:
                        times.append(elapsed(g.start))
                        if e['event']=='call':log(ident,times[-1],e['name'])
                if done:break
                if any(e.get('name')=='ask_user_question' for e in events):asked=True;break
                time.sleep(.1)
            end=elapsed(g.start)
            if not done:f.api('/session/'+sid+'/cancel','POST',{},client)
            after=nt.tree_hash(w)
            for e,t in zip(events,times):e['observed_s']=t
            verdict={};info=[]
            if path:
                for line in path.read_text(encoding='utf8').splitlines():
                    try:r=json.loads(line)
                    except ValueError:continue
                    if r.get('subtype')=='turn_result':verdict=r['systemPayload']
                    ui=(r.get('systemPayload') or {}).get('uiEvent',{})
                    if ui.get('event.name') in ('qwen-code.tool_call','qwen-code.api_error'):
                        info.append({k:ui[k] for k in ('event.name','function_name','duration_ms','success','event.timestamp','error_type') if k in ui})
            n=reconcile(g) if g.live else 0
            last=next((r['text'] for r in reversed(events) if r['event']=='answer'),'')
            result=dict(id=ident,trial=x,session=sid,submitted=launched,wall_s=end,completed=done,native_state=verdict.get('state'),
                 question=asked,game_seen=collision,native_sha256=sha(path.read_bytes()) if path else None,
                 changed_files=sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k)),trace=events,ui=info,
                 final=last if done else '',calls=g.calls.copy(),engine_events_in_interval=n,
                 runtime=f.runtime.name,mode='live' if g.live else 'scripted')
            raw=json.dumps(result,ensure_ascii=False)
            for p,tag in ((w,'<workspace>'),(root,'<fixture>'),(ROOT,'<project>')):
                for k in (8,4,2,1):raw=raw.replace(str(p).replace('\\','\\'*k),tag)
                raw=raw.replace(p.as_posix(),tag)
            save(HERE/'receipts'/(ident+'.json'),json.loads(raw))
            log(ident,end,verdict.get('state'),'requests',len(g.calls),'engine',n,'tokens',sum(c['usage'].get('completion_tokens',0) for c in g.calls))
            f.api('/session/'+sid+'/detach','POST',{},client)
            return result
        finally:f.stop();f.log.close()

def run(mode,lo,hi):
    assert mode in ('live','smoke')
    plan=(locks() if mode=='live' else protocol())['trials']
    with nt.QuietServer(('127.0.0.1',0),Gateway) as g:
        g.live=mode=='live';th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for idx in range(lo,hi+1):
                x=plan[idx-1];ident=x['id'] if g.live else 'smoke-'+x['id']
                if g.live and (HERE/'receipts'/(ident+'.json')).exists():continue
                if g.live:
                    for i in range(120):
                        if game():raise RuntimeError('Game running, holding.')
                        if not nt.environment_at_boundary()['ordinary_model_busy']:break
                        time.sleep(1)
                    if not i<119:raise RuntimeError('Busy')
                r=run_one(g,x,ident)
                assert any(c['full_catalog'] and c['effort']=='xhigh' for c in r['calls'])
                if not g.live:
                    assert r['final']=='Observed.' and r['native_state']=='completed',r['final'][:80]
                    assert ('count over all' in str(r['trace']))==(x['reader']=='structured')
                else:
                    if r['game_seen'] or not r['calls'] or (r['completed'] and not any('engine' in c for c in r['calls'])):raise RuntimeError('Inspect timing/overlap before proceeding')
        finally:g.shutdown();th.join(3)
    log('Finished',mode)
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
