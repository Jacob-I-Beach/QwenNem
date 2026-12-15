"""Inspect only test-only daemon with scripted model responses. No inference."""
from paths7 import *
import sys
sys.path.insert(0,str(HOME.parent/'qop6'))
import bridge as b
n=b.n
import threading,requests,queue,time,uuid,tempfile
def uid():return str(uuid.uuid4())
def listener(f,sid,client,pipe,ready):
    with requests.Session()as h:
        h.trust_env=False
        try:
            with h.get(f.url+'/session/'+sid+'/events',headers={'Authorization':'Bearer '+f.token,'X-Qwen-Client-Id':client,'Accept':'text/event-stream'},stream=True,timeout=(3,110))as r:
                if not r.ok:print('Bad SSE',r.status_code);return
                ready.set()
                for l in r.iter_lines(chunk_size=1):
                    if l.startswith(b'data:'):
                        try:obj=json.loads(l[5:])
                        except (ValueError,TypeError):continue
                        pipe.put(obj)
        except (requests.RequestException,ConnectionError):pass
def post(f,sid,client,text):
    return f.api('/session/'+sid+'/prompt','POST',{'prompt':[{'type':'text','text':text}],'promptId':uid(),'_meta':{'qwen.submittedPrompt':text}},client)
def script(g,q):
    if 'respond_in_schema'in [t['function']['name'] for t in q.get('tools',[])]:return b.old.routes.demo(g,q,'auxiliary',['respond_in_schema'])[0]
    if 'SUGGESTION MODE' in n.compact(q['messages'][-1]):return b''.join(n.cassette(''))
    g.i+=1
    print('Request',g.i,'visible',[(x['role'],str(x.get('content',''))[-124:])for x in q['messages'][-4:]],flush=True)
    if g.i==1:
        return b''.join(n.cassette(tool=('ask_user_question',{'questions':[{'question':'Choose the fixture color','header':'Color','options':[{'label':'Cyan','description':'First'},{'label':'Lime','description':'Second'}],'multiSelect':False}]})))
    if g.i==3:
        code,out=g.f.api('/session/'+g.sid+'/mid-turn-message','POST',{'message':'Change course. No edits. Tell me the current value.','messageId':uid()},g.client)
        print('Mid-turn',code,out)
        return b''.join(n.cassette(tool=('read_file',{'file_path':str(g.w/'toy.txt')})))
    return b''.join(n.cassette('Fixture received.'))
def run():
    n.decide=script
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g,tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        g.key='00';g.arm='A';g.case=dict(notes={});g.i=0;g.inflight=0;g.errors=[];g.flags={};g.live=False
        f=g.f=b.Trial(Path(tmp),g)
        try:
            f.start()
            sid=g.sid=uid()
            code,obj=f.api('/standalone/sessions','POST',{'sessionId':sid})
            client=g.client=obj['clientId'];w=g.w=Path(obj['projectlessOutputDirectory']).resolve();assert w.is_relative_to(f.convs)
            (Path(tmp)/'active.txt').write_text(str(w),encoding='utf8');(w/'toy.txt').write_text('color=cyan\n')
            pipe=queue.Queue();ready=threading.Event();threading.Thread(target=listener,args=(f,sid,client,pipe,ready),daemon=True).start()
            assert ready.wait(4)
            for i,text in enumerate(['Ask me to pick a color.','Read toy.txt and update it.']):
                print('submit',post(f,sid,client,text));start=time.monotonic()
                while time.monotonic()-start<8:
                    try:ev=pipe.get(timeout=.2)
                    except queue.Empty:continue
                    e=ev.get('type','');s=json.dumps(ev)
                    if 'permission'in e.lower() or 'qwenInteractionKind' in s:
                        print('Card',s[:1550])
                        data=ev.get('data',{})
                        rid=data.get('requestId')or ev.get('requestId')
                        if rid and 'user_question'in s:
                            print('Vote',f.api('/session/'+sid+'/permission/'+str(rid),'POST',{'outcome':{'outcome':'selected','optionId':'proceed_once'},'answers':{'0':'Cyan'}},client))
                    if 'complete'in e or 'end'in e:print('Event',s[:270])
                    if e in ('prompt_completed','turn_result'):break
                time.sleep(.3)
                print('State',g.errors, f.api('/session/'+sid+'/mid-turn-messages','GET',None,client))
                path=next(iter(f.home.glob('projects/*/chats/'+sid+'.jsonl')),None)
                if path:print('Stored',[(j.get('type'),j.get('subtype')) for j in [json.loads(l) for l in path.read_text(encoding='utf8').splitlines()] if j.get('type') in ['user','assistant'] or j.get('subtype')=='turn_result'],n.nt.trace_for(path)[0][-2:])
        finally:f.stop();f.log.close();g.shutdown();th.join(3)
if __name__=='__main__':run()
