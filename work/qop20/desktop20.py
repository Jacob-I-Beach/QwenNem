"""Re-use the bundled Desktop agent through its isolated local session API. Only these fixtures are visible."""
from paths20 import *
import run20 as run,desktop19 as desk,analysis19 as privacy,contextlib,tempfile,shutil,collections
st=run.st
def setup(root,bank):
    desk.install(root)
    delegate=desk.lab.session
    def choose(g,tag,item,folder):
        # Each pair reuses its empty workspace path and deterministic session ID in freshly created profiles.
        assert tag in bank
        real=bank[tag]
        assert set(real)<=set(['prompts','files','catalog'])and 'key'not in real
        return delegate(g,tag,real,folder)
    desk.lab.session=choose
def dry():
    bank={k:dict(prompts=['Read the sample.'],files={'memo.txt':'Probe found.'})for k in ('91X','91Y')}
    folder=H/'dry';folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as d:
        setup(Path(d).resolve(strict=True),bank)
        desk.drv.e.batch(folder,{'91':{}},list(bank),False,limit=15)
    r=[read(folder/(tag+'.json'))for tag in bank]
    for t in r:
        e=t['events'][0];assert e['stop']=='end_turn'and e['final']=='Probe found.'and not e['changed']and not t['errors']
    assert r[0]['events'][0]['calls'][0]['sha256']==r[1]['events'][0]['calls'][0]['sha256']
    save(RESULTS/'agent-smoke.json',dict(equals=True,scoped_read=True,driver=sha(H/'desktop20.py'),identity=sha(LAST/'desktop19.py')))
    print('Synthetic tool and restart controls passed.')
def inspect(p,rows,place):
    d=run.svc.inspect(p)
    evidence={};j=0
    for tag in rows:
        a=read(place/(tag+'.json'))
        record=privacy.scrub(a)
        assert not record['game']and not record['errors'],tag
        u=[v for t in record['events']for v in t['calls']]
        assert u and all(v['effort']=='xhigh' for v in u if v['phase']=='ordinary')
        for t in record['events']:assert t['engine_events']==len(t['calls'])
        for i,x in enumerate(u):
            entry=d['usage'][j];obs=d['records'][j];j+=1
            assert x['engine']==entry
            if x['usage']:assert all(x['usage'][k]==entry[k]for k in ('completion_tokens','prompt_tokens'))
            else:assert entry['finish']=='cut'
            assert obs['reset']['reset']==(d['config']['policy']['reset']and i==0)
        evidence[tag]=record
    assert j==len(d['records'])==len(d['usage'])
    d.update(tags=rows,events=evidence)
    return d
def live(root_path,result,policy='numbers',overlay=None):
    run.require()
    assert read(RESULTS/'agent-smoke.json')['driver']==sha(H/'desktop20.py')
    tests=read(SUITE/'inputs.json')['projects']
    order=read(SUITE/'protocol.json')['order']
    target=root_path/'traces';target.mkdir(exist_ok=True,parents=True)
    manifest=root_path/'temp-root'
    if not manifest.exists():manifest.write_text(tempfile.mkdtemp(prefix='run-'),encoding='utf8')
    root=Path(manifest.read_text('utf8')).resolve(strict=True)
    assert root.parent==Path(tempfile.gettempdir()).resolve() and re.fullmatch(r'run-[a-z0-9_-]{8}',root.name)and not list(root.iterdir())
    setup(root,tests)
    for ix in range(2):
        file=result/('agent-'+str(ix)+'.json')
        if file.exists():continue
        phase=order[ix*24:ix*24+24];p=root_path/('agent-'+str(ix))
        assert not p.exists()and not any((target/(k+'.json')).exists()for k in phase)
        with run.worker(p,policy,overlay)as z:
            desk.ACTIVE.clear();desk.ACTIVE.update(z)
            desk.drv.e.batch(target,{a[:2]:{}for a in phase},phase,True,limit=15)
            st.idle()
        d=inspect(p,phase,target)
        save(file,d)
        print('Verified',ix+1,len(phase),'projects',len(d['usage']),'engine calls',now(),flush=True)
    if root.exists()and not list(root.iterdir())and root.resolve()==root and not root.is_symlink()and not os.path.isjunction(root):root.rmdir()
def main():
    st.ROOT_BENCH=W
    with st.reserve('applications')as root:live(root,RESULTS)
if __name__=='__main__':
    if '--live'in sys.argv:main()
    else:dry()
