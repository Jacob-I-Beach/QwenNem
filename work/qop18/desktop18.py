"""Real bundled Desktop agent with isolated workspaces and loopback-only research inference. No personal data."""
from paths18 import *
import run18,service18 as s,projects18 as work,tempfile,types,http.client,threading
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
def pilot():
    bank={'91':dict(prompts=['Read the sample.'],files={'memo.txt':'Probe found.'})}
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as d:
        install(Path(d).resolve(strict=True))
        drv.e.batch(H/'desktop-smoke',bank,['91A','91B'],False,limit=15)
    ds=[read(H/'desktop-smoke'/('91'+k+'.json'))for k in 'AB']
    for v in ds:
        a=v['events'][0];assert a['stop']=='end_turn'and any(t['event']=='tool'for t in a['trace'])
        assert not a['changed']and not v['errors'] and a['final']=='Probe found.'
    assert ds[0]['events'][0]['calls'][0]['sha256']==ds[1]['events'][0]['calls'][0]['sha256']
    print('Two isolated bundled-agent controls passed, identical prompt, scoped read and handoff.')
def run(seq):
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as d,st.reserve('agent')as root:
        install(Path(d).resolve(strict=True))
        for stage in seq:
            arm,keys,suffix=stage
            folder=root/(arm+suffix);out=H/'sessions'
            tags=[k+suffix for k in keys]
            assert all(not(out/(q+'.json')).exists()for q in tags)
            with run18.backend(folder,arm)as z:
                ACTIVE.clear();ACTIVE.update(z)
                drv.e.batch(out,work.cases(),tags,True,limit=15)
                st.idle()
                assert all((out/(tag+'.json')).exists()for tag in tags)
            r=s.inspect(folder);r['tags']=tags
            save(OUT/('desktop-'+suffix+'.json'),r)
            print('Validated',len(tags),'sessions',len(r['usage']),'requests',now(),flush=True)
if __name__=='__main__':pilot()
