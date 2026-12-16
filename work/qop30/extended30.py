"""A distinct repeat on every deadline-affected project. The original 90 s study stays intact."""
from common30 import *
import desktop30 as primary,queue,types,inspect
from mask29 import facts
from grade_code30 import assess
dest=H/'extended'
def timer():
    # events9.attach installs one timer, recovery9.install then supplies the active listener.
    assert d.lab.drain is d.drv.recover.drain
    d.lab.drain=primary.widen(d.lab.drain,{'90 if g.live else':'150 if g.live else'})
    assert any(i.argval==150 for i in __import__("dis").get_instructions(d.lab.drain))
def proof():
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        primary.setup(Path(tmp).resolve())
        def simulated():
            t=time.monotonic()
            f=types.SimpleNamespace(observer={},home=Path(tmp),api=lambda *a:None)
            g=types.SimpleNamespace(f=f,start=t-105,errors=[],live=True,sid='clock-check',client='client')
            q=queue.Queue();q.put((t,dict(type='turn_complete',promptId='end',data=dict(stopReason='end_turn'))))
            return d.lab.drain(g,q,'end')[0]
        a=simulated();timer();b=simulated()
        assert (a,b)==('deadline','end_turn')
        return dict(elapsed_simulated=105,old=a,adjusted=b)
def register():
    return freeze(OUT/'timer-plan.json',dict(code=sha(H/'extended30.py'),protocol=sha(OUT/'protocol.json'),
        decision='Discovered during the first comparison that the recovery listener replaced the intended 150 second timer with a 90 second timer. Preserve all results as the common 90 second run. Re-run every project having any deadline under all four treatments at 150 seconds in separate profiles. No substitution, pooling or 150 second claim for the full suite. Compare within rerun. Report differing starts across runs.',
        listener=sha(Path(d.drv.recover.__file__)),elapsed=150))
def tasks():
    p=read(OUT/'protocol.json');selected=[]
    for x in p['blocks']:
        for key in x['ids']:
            if any(e['stop']=='deadline' for arm in 'GJKL'for e in read(F/(key+arm+'.json'))['events']):
                selected.append(key)
    return selected
def run():
    register()
    keys=tasks();freeze(OUT/'extended-ids.json',keys)
    assert read(OUT/'timer-check.json')['adjusted']=='end_turn'
    print('Deadline-affected projects',keys,now(),flush=True)
    if not keys:return
    jobs=read(OUT/'projects.json')
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        primary.setup(Path(tmp).resolve());timer()
        with st.reserve('extended')as root:
            for j,t in enumerate('KLJG'):
                group=[k+t for k in keys];loc=root/t;out=OUT/f'extended-batches/{t}.json'
                if out.exists():continue
                if not loc.exists():
                    assert not any((dest/(k+'.json')).exists()for k in group)
                    with use(loc):d.drv.e.batch(dest,jobs,group,True,limit=20);st.idle()
                old=primary.F
                try:primary.F=dest;save(out,primary.audit(group,loc))
                finally:primary.F=old
                print('Extended worker',t,now(),flush=True)
def collect():
    jobs=read(OUT/'projects.json');spec=read(OUT/'criteria.json')
    data={}
    for k in tasks():
        first=set()
        for t in 'GJKL':
            a=read(dest/(k+t+'.json'));e=a['events']
            before=read(F/(k+t+'.json'))['events'][0]['calls'][0]['original30']
            opening=e[0]['calls'][0]['original30'];first.add(opening)
            m=facts(k,a,jobs,dict(tests={}))
            if 'test'in spec[k]:
                obj=spec[k]['test'];m['checks']=assess(m['files'].get(obj['file'],''),obj)
            data[k+t]=dict(attempt=m,opening=opening,initial_equals_prior=opening==before,seconds=[x['wall_s']for x in e],
                calls=[dict(phase=c['phase'],engine=c['engine'],sampler=c['sampler'],seed=c['seed30'])for v in e for c in v['calls']])
        assert len(first)==1
    save(OUT/'extended.json',data)
if __name__=='__main__':
    if '--live'in sys.argv:run();collect()
    elif '--collect'in sys.argv:collect()
    else:
        print(register())
        result=proof();print(result);save(OUT/'timer-check.json',result)
