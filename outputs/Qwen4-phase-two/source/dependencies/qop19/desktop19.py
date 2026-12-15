"""Real bundled Desktop agent with isolated workspaces and loopback-only research inference. No personal data."""
from paths19 import *
import service19 as s,tempfile,types,http.client,threading
sys.path.insert(0,str(H.parent/'qop15'))
import native15 as prev
n=prev.n;drv=prev.drv;lab=prev.lab;st=s.st
ACTIVE={}
def install(place):
    prev.setup(place)
    # Intercept only this copy of the native research gateway. The credential never enters the agent.
    def idle():
        st.idle()
        v=ACTIVE['call']('/api/stats')
        assert v['device']=='NVIDIA GeForce RTX 4060'and v['model']=='qwen4-local'and v['ctx']==135168 and not v['unloaded']
        return not v['busy']
    n.idle=idle
    n.read_ledger=lambda:s.ledger(ACTIVE['folder'])
    class Connection(http.client.HTTPConnection):
        def __init__(self,host,port,timeout=95):
            assert host=='127.0.0.1' and port==8097
            super().__init__('127.0.0.1',int(ACTIVE['url'].rsplit(':',1)[1]),timeout=timeout)
        def request(self,method,url,body,headers):
            assert method=='POST'and url=='/v1/chat/completions'
            st.idle()
            super().request(method,url,body,dict(headers,Authorization='Bearer '+ACTIVE['key']))
    n.http=types.SimpleNamespace(client=types.SimpleNamespace(HTTPConnection=Connection))
    old=n.generate
    def generate(g,q,phase):
        if g.live:
            marker=ACTIVE['marker']
            if ACTIVE['config']['policy']['reset']:
                if not g.started18:assert marker.is_file()
                elif marker.exists():marker.unlink()
            g.started18=True
        return old(g,q,phase)
    n.generate=generate
    sess=lab.session
    def session(g,tag,item,folder):
        g.started18=False
        if g.live:
            st.idle()
            s.boundary(ACTIVE,True)
        return sess(g,tag,item,folder)
    lab.session=session
    n.demo=prev.demo
