"""Native sessions with identical real tools and a local, deterministic evidence catalog."""
from base25 import *
import run24 as prev,select25 as selector,reviewer24 as rev,cases25
d=prev.desk;s=prev.svc;s.st.ROOT_BENCH=W
def setup(temp):
    d.install(temp)
    profile=d.lab.profile;generate=d.n.generate
    def agent(root,g):
        assert g.ticket[-1] in ARMS
        g.condition='B'
        x=profile(root,g)
        file=x.home/'settings.json';cfg=read(file)
        args=cfg['mcpServers']['local_workbench']['args']
        assert Path(args[2]).name=='service10.py'
        args[2]=str(PRIOR.parent/'qop22/desk22.py')
        catalog=root/'desk/index.json';data=read(catalog)
        assert data==g.item['catalog']and 'mode' not in data
        save(catalog,dict(data,intervention='reader'));save(file,cfg)
        return x
    d.lab.profile=agent
    def run(g,q,phase):
        if phase!='ordinary':return generate(g,q,phase)
        letter=g.ticket[-1];view=g.views[-1];text=g.case['prompt']
        b=rev.direct(q);elapsed=d.lab.clock(g)
        docs,u=selector.state(text,b['messages'],g.views[:-1],elapsed)
        view.update(selection=u,original=stable(b),arm=letter,packet_hash=stable(docs),first_call=len(g.calls))
        if letter in 'CS'and u['front_eligible']:
            u['front_applied']=True
            b=selector.annotate(b,selector.START)
        if letter=='C' and u['eligible']:
            u['triggered']=True;u['cue']=True
            b=selector.annotate(b,selector.CUE)
        if (letter=='E'and rev.ready(docs,g.views[:-1],elapsed))or(letter=='S'and u['eligible']):
            u['triggered']=True
            req=rev.review_body(b,text,docs,'I')
            probe=view['probe']=dict(start=d.lab.clock(g),decision='aborted',sources=len(docs),request=stable(req))
            wire,draft,op,finish=generate(g,req,'review')
            assert not op
            result,candidate=rev.interpret(draft,finish,docs)
            probe.update(text=draft,finish=finish,decision=result,end=d.lab.clock(g))
            if result=='answer':b=rev.feedback(b,candidate)
            if g.cancel:raise TimeoutError('Cancelled during local review')
        view['served']=stable(b)
        return generate(g,b,phase)
    d.n.generate=run
def reconcile(folder,tags,dest=R):
    before=prev.R
    try:
        prev.R=dest
        return prev.reconcile(folder,tags)
    finally:prev.R=before
def smoke():
    jobs=cases25.fixtures()[0];t='51';order=[t+k for k in ARMS];link=next(iter(jobs[t]['catalog']['pages']))
    def stub(g,q,phase,names):
        if phase=='auxiliary':return d.prev.demo(g,q,phase,names)
        if phase=='review':return d.n.cassette('Synthetic opinion. '+link)
        if len(g.views)==1:return d.n.cassette(tool=('mcp__local_workbench__read_source',dict(url=link,focus='visitors')))
        if len(g.views)==2:return d.n.cassette(tool=('mcp__local_workbench__search_sources',dict(query='Pike Observatory')))
        blob=str(q['messages'])
        return d.n.cassette('Draft'if 'Synthetic opinion.'in blob else'Cue'if selector.CUE in blob else'Done')
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as parent:
        setup(Path(parent).resolve(strict=True));d.n.demo=stub
        d.drv.e.batch(H/'smoke',jobs,order,False,limit=18)
    rs=[read(H/('smoke/'+t+'.json'))['events'][0]for t in order]
    assert len({e['calls'][0]['sha256']for e in rs})==1
    for e in rs:assert e['stop']=='end_turn' and not e['changed']
    assert [sum(c['phase']=='review'for c in e['calls'])for e in rs]==[0,1,0,1]
    assert [i for i,v in enumerate(rs[1]['views'])if 'probe'in v]==[1]
    assert [i for i,v in enumerate(rs[3]['views'])if 'probe'in v]==[2]
    assert rs[0]['final']=='Done'and rs[2]['final']=='Cue'and rs[3]['final']=='Draft'
    save(OUT/'smoke.json',dict(control='Scripted gateway through actual study tools, no quality score',arms=ARMS,
        driver=sha(H/'run25.py'),selector=sha(H/'select25.py'),opening_match=True,review_counts=[0,1,0,1],checks=selector.tests()))
def live():
    from plan25 import verify
    protocol=verify()
    R.mkdir(exist_ok=True);jobs=read(OUT/'jobs.json')['cases']
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as parent:
        setup(Path(parent).resolve(strict=True))
        with s.st.reserve('main')as root:
            for i,order in enumerate(protocol['order']):
                out=OUT/f'worker-{i}.json'
                if out.exists():continue
                folder=root/('fixed'+str(i));k=str(91+i)
                tags=[k+'N']+order;prime=dict(prompts=['Reply only with Ready.'],files={},catalog=dict(pages={}))
                assert not folder.exists()and not any((R/(t+'.json')).exists()for t in tags)
                with s.serve(folder,'numbers')as z:
                    d.ACTIVE.clear();d.ACTIVE.update(z)
                    d.drv.e.batch(R,dict(jobs,**{k:prime}),tags,True,limit=18)
                    s.st.idle()
                save(out,reconcile(folder,tags))
                print('Verified',i,now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:smoke()
