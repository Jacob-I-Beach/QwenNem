"""Match prior synthetic tool graphs with denser scripted events, compare old and new event consumption."""
from events9 import *
import repro9,events9,types
def event_trace(g,q,phase,names):
    frames=repro9.simulation(g,q,phase,names)
    if phase!='ordinary' or len(g.views)!=len(repro9.prior[g.key+'T']['events'][0]['views']):return frames
    v=repro9.prior[g.key+'T']['events'][0]
    usage=v['calls'][-1]['usage']
    final=v['final']
    n_text=len(final)//4
    n_blank=usage['completion_tokens']-n_text
    def chunk(delta,stop=None):
        item=dict(id='simulated',object='chat.completion.chunk',created=1,model='qwen4-local',choices=[dict(index=0,delta=delta,finish_reason=stop)])
        if stop:item.update(usage=usage)
        return ('data: '+n.compact(item)+'\n\n').encode()
    out=[chunk(dict(role='assistant'))]
    out+=[chunk(dict(reasoning_content='xy'))for _ in range(n_blank)]
    out+=[chunk(dict(content=final[i*len(final)//n_text:(i+1)*len(final)//n_text]))for i in range(n_text)]
    return [*out,chunk({},'stop'),b'data: [DONE]\n\n']
def run():
    freeze(OUT/'retrace-design.json',dict(script=sha(H/'retrace9.py'),plan='Two scripted tool histories with the original released answer, original final completion usage and inert chunk padding. Test old byte-at-a-time reading plus game polling per event, then the buffered reader and periodic polling. Budget 12 seconds from synthetic submission, with no timing delays. A failed reproduction leaves the historical cause unresolved.'))
    runner8.setup();attach();n.demo=event_trace
    class ByteStream(requests.Session):
        def get(self,url,*a,**kw):
            r=super().get(url,*a,**kw)
            if url.endswith('/events'):
                lines=r.iter_lines;r.iter_lines=lambda **kw:lines(chunk_size=1)
            return r
    class ObservedQueue:
        def __init__(self,pipe):self.pipe=pipe
        def get(self,*a,**kw):
            n.game()
            return self.pipe.get(*a,**kw)
    def watch(g,pipe,pid):
        return events9.drain(g,ObservedQueue(pipe)if g.condition=='L'else pipe,pid)
    def subscribe(f,*rest):
        events9.requests=types.SimpleNamespace(Session=ByteStream,RequestException=requests.RequestException)if f.gateway.condition=='L'else requests
        events9.feed(f,*rest)
    lab.drain=watch;lab.listener=subscribe
    batch(H/'retrace',repro9.grade8.TASKS,['08L','12T','12L','08T'],False,12)
if __name__=='__main__':run()
