"""Matched disposable profiles. Use identical workspace bytes for each session and a fresh profile for every run."""
from base10 import *
import types,contextlib,tempfile,uuid,re
import events9 as e,recovery9 as recover,coach10
n=e.n;lab=e.lab
def setup(place):
    e.runner8.connected.setup();e.attach();recover.install()
    stock=lab.profile
    def profile(root,g):
        f=stock(root,g)
        cfg=read(f.home/'settings.json')
        directory=root/'desk'
        save(directory/'index.json',g.item.get('catalog',{}))
        bench=cfg['mcpServers']['local_workbench']
        bench['args']=['-I','-B',str(H/'service10.py'),str(directory)]
        cfg['permissions']['allow'].append('mcp__local_workbench__check_saved_function')
        if g.condition=='T':
            cfg['hooks'].setdefault('UserPromptSubmit',[]).append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(H/'coach10.py')],timeout=5)]))
        save(f.home/'settings.json',cfg)
        return f
    lab.profile=profile
    original=n.decide
    def dispatch(g,q):
        old=len(g.views)
        if q.get('reasoning_effort')=='xhigh' and 'mcp__local_workbench__read_source'in n.compact(q.get('tools',[])):
            blob=n.compact(q['messages'])
            if 'Approval is consumed once' in blob:
                x=blob.count(coach10.ADD)
                assert x==int(g.condition=='T'),('wrong lesson',x)
                stripped=blob.replace(coach10.ADD,'')
                g.observed.append(dict(count=x,workspace=digest(str(g.w).encode()),stripped=digest(stripped.encode()),sees_checker='check_saved_function'in n.compact(q.get('tools',[])) or 'check_saved_function' in blob))
        try:return original(g,q)
        finally:
            if len(g.views)>old:g.views[-1]['context_receipt']=g.observed[-1]
    n.decide=dispatch
    # TemporaryDirectory above creates a new, unique empty OS directory. Only this fresh study directory is used.
    @contextlib.contextmanager
    def scratch(**kwargs):
        path=place/'study'
        assert place.resolve()==place and path.resolve().parent==place and not path.exists()
        path.mkdir()
        try:yield str(path)
        finally:
            dest=place/('used-'+uuid.uuid4().hex)
            assert path.resolve()==path and dest.resolve().parent==place and path.parent==place and not dest.exists()
            for i in range(25):
                try:path.rename(dest);break
                except PermissionError:
                    if i==24:raise
                    time.sleep(.12)
    lab.tempfile=types.SimpleNamespace(TemporaryDirectory=scratch)
    orig=lab.session
    # The standalone output directory derives from session ID. These IDs repeat only inside physically new, disposable profiles.
    def session(g,tag,item,folder):
        g.observed=[]
        sid=str(uuid.uuid5(uuid.NAMESPACE_OID,'initiative-fixture/'+tag[:2]))
        original_uid=lab.uid
        def sess_id():
            lab.uid=original_uid
            return sid
        lab.uid=sess_id
        try:return orig(g,tag,item,folder)
        finally:lab.uid=original_uid
    lab.session=session
def demo(g,q,phase,names):
    if phase=='auxiliary':return lab.b.old.routes.demo(g,q,phase,names)
    no=len(g.views);p=str(g.w/'sample.py')
    def call(k,a):
        t=(k,a)if k in names else('tool_call',dict(name=k,arguments=a))
        return [re.sub(rb'demo_\d+',('smoke_'+str(no)).encode(),v)for v in n.cassette(tool=t)]
    if no==1:return call('read_file',dict(file_path=p))
    if no==2:return call('edit',dict(file_path=p,old_string='x+2',new_string='x+3'))
    if no==3:return call('mcp__local_workbench__check_saved_function',dict(path='sample.py',function='bump',cases=[dict(args=[3],expected=6)]))
    return n.cassette('Test finished.')
def batch(live,seq,bank):
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as d:
        setup(Path(d).resolve(strict=True));n.demo=demo
        folder=H/('runs'if live else'smoke')
        e.batch(folder,bank,seq,live=live,limit=15)
        if live:print('End state',n.idle(),now(),flush=True)
def pilot():
    bank={'91':dict(prompts=['Please change sample.py.'],files={'sample.py':'def bump(x):\n    return x+2\n'})}
    seq=['91C','91T','91Cr']
    batch(False,seq,bank)
    data=[read(H/'smoke'/(tag+'.json'))for tag in seq]
    assert len(set(r['events'][0]['views'][0]['context_receipt']['workspace']for r in data))==1
    assert data[0]['events'][0]['calls'][0]['sha256']==data[-1]['events'][0]['calls'][0]['sha256']
    for r in data:
        t=r['events'][0]
        assert t['stop']=='end_turn' and 'x+3' in r['files']['sample.py']
        assert any('source_sha256'in str(z)and 'passed' in str(z)for z in t['trace']if z['event']=='tool')
    print('Matched paths and request hashes, execution, checker, cleanup verified.')
if __name__=='__main__':
    if '--live' in sys.argv:
        import tasks10,judge10
        print('Experiment digest',judge10.lock(),flush=True)
        assert n.idle() and not n.game()
        batch(True,tasks10.ORDER,tasks10.TASKS)
    else:pilot()
