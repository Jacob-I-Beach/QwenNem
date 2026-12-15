from base import *
import sys,threading,tempfile,types
sys.path.insert(0,str(HERE.parent/'qop5'))
import desktop as previous
n=previous.n
n.HERE=HERE
n.tempfile=types.SimpleNamespace(TemporaryDirectory=lambda **kw:tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True))
(HERE/'smoke').mkdir(exist_ok=True)
path=HERE/'event-shapes.jsonl'
class Probe(n.Study):
    def __init__(self,root,g):
        super().__init__(root,g)
        f=self.home/'settings.json';cfg=read(f)
        for kind in ['UserPromptSubmit','PostToolUse','PostToolUseFailure']:
            cfg['hooks'].setdefault(kind,[]).append({'matcher':'.*','hooks':[{'type':'command','command':sys.executable,'args':['-I','-B',str(HERE/'event_shape.py'),str(path)],'timeout':5}]})
        save(f,cfg)
n.Study=Probe
if __name__=='__main__':
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway) as g:
        g.live=False;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:n.run_one(g,'15A')
        finally:g.shutdown();th.join(3)
    print(path.read_text()[-1800:])
