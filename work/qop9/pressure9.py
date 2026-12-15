"""Test whether synthetic burst count, metadata or timing can make a real subscriber lose its turn-end event."""
from events9 import *
import channel9 as proto,events9,types
CONFIG={'31':(12,1229,'burst',None),'32':(944,1229,'burst',None),
        '33':(1200,1229,'burst',None),'34':(1200,1229,'paced',None),'35':(1200,289,'burst',None),
        '36':(1200,1229,'burst',2048),'37':(1200,1229,'burst',16)}
def set_listener():
    class Client(requests.Session):
        def get(self,url,*a,**kw):
            bound=getattr(self,'max_queue',None)
            if bound and url.endswith('/events'):url+='?maxQueued='+str(bound)
            return super().get(url,*a,**kw)
    events9.requests=types.SimpleNamespace(Session=Client,RequestException=requests.RequestException)
    def listen(f,*a):
        Client.max_queue=CONFIG[f.gateway.key][-1]
        return events9.feed(f,*a)
    lab.listener=listen
def run():
    freeze(OUT/'stream-design.json',dict(config=CONFIG,source=sha(H/'pressure9.py'),frame_code=sha(H/'channel9.py'),
     test='Real isolated Desktop agent, scripted model transport only. Same inert text and delivered answer. Vary chunk count, reported token usage, burst pacing, and event queue per subscriber. Look for explicit eviction, position of stored result and matching completion signal. Seven-second simulated deadline. No inference. No prior timeout is regraded from this test.'))
    proto.CASES={k:o[:3]for k,o in CONFIG.items()}
    set_listener();proto.run()
if __name__=='__main__':run()
