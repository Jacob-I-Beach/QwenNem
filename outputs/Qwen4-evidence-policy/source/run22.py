"""Isolated Desktop and synthetic source service. No live profile edits or external searches."""
from base22 import *
import desktop19 as d,service19 as s,driver21 as prior,policy21 as pol,tempfile,copy
s.st.ROOT_BENCH=W
def setup(place):
    d.install(place)
    previous=d.lab.profile;old=d.n.generate
    def profile(root,g):
        letter=g.ticket[-1];assert letter in 'HDSE'
        g.condition='B'
        agent=previous(root,g)
        file=agent.home/'settings.json';cfg=read(file)
        directory=root/'desk'
        assert Path(cfg['mcpServers']['local_workbench']['args'][2]).name=='service10.py'
        cfg['mcpServers']['local_workbench']['args'][2]=str(H/'desk22.py')
        mode=g.item.get('variant','')if letter=='E'else''
        f=directory/'index.json';assert read(f)==g.item.get('catalog',{})
        save(f,dict(read(f),intervention=mode))
        if mode=='scope':
            rule=root/'request.txt';rule.write_bytes(g.item['prompts'][0].encode('utf8'))
            cfg['hooks'].setdefault('PreToolUse',[]).append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(H/'scope22.py'),str(rule),str(g.audit)],timeout=5)]))
        save(file,cfg)
        return agent
    d.lab.profile=profile
    def generate(g,q,phase):
        if phase!='ordinary':return old(g,q,phase)
        assert q['reasoning_effort']=='xhigh' and q['thinking_budget']==896 and q['max_tokens']==1536
        arm=g.ticket[-1];why=pol.first(g.case['prompt'])
        high=arm=='H' or arm in 'SE'and bool(why)
        state=g.views[-1];state.update(unmodified=stable(q),arm=arm,controller_high=high,
            prior_observations=stable(pol.observations(q)),initial_reasons=why)
        payload=copy.deepcopy(q)
        if not high:
            payload['reasoning_effort']='none'
            payload.pop('thinking_budget',None);payload['chat_template_kwargs']['enable_thinking']=False
        return old(g,payload,phase)
    d.n.generate=generate
def smoke():
    items={'81':dict(prompts=['Please report a value from demo.txt.'],files={'demo.txt':'signal\n'},variant='scope'),
           '82':dict(prompts=['Update demo.txt with a new value.'],files={'demo.txt':'signal\n'},variant='scope')}
    order=['81D','81H','81S','81E','82E']
    folder=H/'smoke'
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as p:
        setup(Path(p).resolve(strict=True))
        def action(g,q,phase,names):
            if phase=='auxiliary':return d.prev.demo(g,q,phase,names)
            file=str(g.w/'demo.txt')
            if len(g.views)==1:return d.n.cassette(tool=('read_file',dict(file_path=file)))
            if len(g.views)==2:return d.n.cassette(tool=('write_file',dict(file_path=file,content='new')))
            return d.n.cassette('Completed.')
        d.n.demo=action
        d.drv.e.batch(folder,items,order,False,limit=20)
    z={k:read(folder/(k+'.json'))for k in order}
    assert all(z[k]['files']['demo.txt']=='new' for k in order if k!='81E')
    assert z['81E']['files']['demo.txt']=='signal\n'and z['81E']['journal'][0]['held']and not z['82E']['journal'][0]['held']
    assert all(x['events'][0]['stop']=='end_turn'for x in z.values())
    assert len({z[k]['events'][0]['views'][0]['unmodified']for k in order[:4]})==1
    assert [z[k]['events'][0]['calls'][0]['effort'] for k in order[:4]]==['none','xhigh','none','none']
    save(OUT/'smoke.json',dict(at=now(),common_inputs=True,correct_modes=True,authorized_save=True,unrequested_held=True,
         injected_calls=True,script=sha(H/'run22.py')))
def run():
    import design22
    lock=design22.verify();input_data=read(OUT/'input.json')
    R.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as p:
        setup(Path(p).resolve(strict=True))
        with s.st.reserve('campaign')as host:
            for i,order in enumerate(lock['schedule']):
                target=OUT/f'worker-{i}.json'
                if target.exists():continue
                folder=host/('adaptive'+str(i))
                primers=[str(91+i)+k for k in ('DH'if i%2 else'HD')]
                tags=primers+order;items=dict(input_data)
                items[primers[0][:2]]=prior.PRIME
                assert not folder.exists()and all(not(R/(k+'.json')).exists()for k in tags)
                with s.serve(folder,'adaptive')as z:
                    d.ACTIVE.clear();d.ACTIVE.update(z)
                    d.drv.e.batch(R,items,tags,True,limit=15)
                    s.st.idle()
                data=prior.postcheck(folder,tags,R)
                save(target,data)
                print('Verified worker',i,len(data['records']),now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:smoke()
