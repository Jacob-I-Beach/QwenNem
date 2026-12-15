"""A Desktop simulation with identical inert content. Vary the number of events while keeping reported usage constant. No inference."""
from events9 import *
import http.client
CASES={'31':(12,1229,'burst'),'32':(944,1229,'burst'),'33':(1200,1229,'burst'),'34':(1200,1229,'paced'),'35':(1200,289,'burst'),'36':(1200,1229,'burst'),'37':(1200,1229,'paced')}
TEXT='The copy is stored. The answer for this test is silver.'
def frames(total,reported):
    marker='x'*2400
    def line(delta,why=None):
        v={'id':'event_test','created':1,'model':'qwen4-local','object':'chat.completion.chunk','choices':[dict(index=0,delta=delta,finish_reason=why)]}
        if why:v['usage']={'completion_tokens':reported,'prompt_tokens':128,'total_tokens':128+reported}
        return ('data: '+n.compact(v)+'\n\n').encode()
    yield line(dict(role='assistant'))
    for ix in range(total):yield line(dict(reasoning_content=marker[2400*ix//total:2400*(ix+1)//total]))
    for word in TEXT.split(' '):yield line(dict(content=word+' '))
    yield line({},'stop')
    yield b'data: [DONE]\n\n'
def demo(g,q,phase,names):
    if phase=='auxiliary':return lab.b.old.routes.demo(g,q,phase,names)
    return list(frames(*CASES[g.key][:2]))
class Gateway(n.Gateway):
    def respond(self,data,typ='application/json',status=200):
        if typ!='text/event-stream' or CASES[self.server.key][2]!='paced':return super().respond(data,typ,status)
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.end_headers()
        try:
            for i in range(0,len(data),3200):
                self.wfile.write(data[i:i+3200]);self.wfile.flush();time.sleep(.015)
        except OSError:pass
def run():
    runner8.setup();attach();n.Gateway=Gateway;n.demo=demo
    items={k:dict(mode='empty',prompts=['Tell me the test color.'],files={})for k in CASES}
    batch(H/'channel',items,[x+'C'for x in (sys.argv[1:]or list(CASES))],False,7)
if __name__=='__main__':run()
