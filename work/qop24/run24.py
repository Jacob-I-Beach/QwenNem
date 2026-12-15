"""Use the live local agent in synthetic, disposable profiles. The journal keeps visible evidence and model costs."""
from base24 import *
import reviewer24 as rev,cases24,desktop19 as desk,service19 as svc,analysis19
svc.st.ROOT_BENCH=W
def setup(temp):
    desk.install(temp)
    prior=desk.lab.profile;generate=desk.n.generate
    def profile(root,g):
        assert g.ticket[-1]in ARMS
        g.condition='B'
        x=prior(root,g)
        f=x.home/'settings.json';cfg=read(f)
        path=cfg['mcpServers']['local_workbench']['args']
        assert Path(path[2]).name=='service10.py'
        path[2]=str(LAST/'desk22.py')
        table=root/'desk/index.json';catalog=read(table)
        assert catalog==g.item['catalog']and 'mode'not in catalog
        save(table,dict(catalog,intervention='reader'))
        save(f,cfg)
        return x
    desk.lab.profile=profile
    def call(g,q,phase):
        if phase!='ordinary':return generate(g,q,phase)
        arm=g.ticket[-1];x=g.views[-1]
        raw=rev.direct(q);docs=rev.extract(raw['messages'])
        time_s=desk.lab.clock(g)
        eligible=rev.ready(docs,g.views[:-1],time_s)
        x.update(original=stable(raw),arm=arm,visible_record_count=len(docs),eligible=eligible,packet_hash=stable(docs),first_call=len(g.calls))
        if eligible and arm in 'FI':
            body=rev.review_body(raw,g.case['prompt'],docs,arm)
            r=x['probe']=dict(start=time_s,sources=len(docs),decision='aborted',request=stable(body))
            wire,text,op,finish=generate(g,body,'review')
            assert not op
            how,draft=rev.interpret(text,finish,docs)
            r.update(text=text,eligible_for_display=False,decision=how,end=desk.lab.clock(g),finish=finish)
            if how=='answer':raw=rev.feedback(raw,draft)
            if g.cancel:raise TimeoutError('Cancelled during advisory assessment')
        return generate(g,raw,phase)
    desk.n.generate=call
def smoke():
    path=H/'smoke';test=cases24.cases()[0]['31']
    def mock(g,q,phase,names):
        if phase=='auxiliary':return desk.prev.demo(g,q,phase,names)
        link=next(iter(test['catalog']['pages']))
        if phase=='review':return desk.n.cassette('Provisional reply. '+link)
        if len(g.views)==1:return desk.n.cassette(tool=('mcp__local_workbench__read_source',dict(url=link,focus='registration point')))
        return desk.n.cassette('Final after independent review.' if 'Provisional reply.'in str(q['messages'])else 'Final without review.')
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
        setup(Path(folder).resolve(strict=True))
        desk.n.demo=mock
        desk.drv.e.batch(path,{'31':test},['31N','31F','31I'],False,limit=18)
    rows=[read(path/('31'+t+'.json'))['events'][0]for t in ARMS]
    assert all(w['stop']=='end_turn'and not w['changed'] for w in rows)
    assert len({w['calls'][0]['sha256']for w in rows})==1
    print([(e['final'],e['views'][-1]['visible_record_count'])for e in rows])
    assert rows[0]['final']=='Final without review.' and all(e['final']=='Final after independent review.'for e in rows[1:])
    save(OUT/'smoke.json',dict(test='Scripted operation paths only, no quality score',same_opening=True,results=[e['final'] for e in rows],driver=sha(H/'run24.py'),reviewer=sha(H/'reviewer24.py')))
def reconcile(folder,tags):
    obj=svc.inspect(folder);pos=0;data={};races=[]
    for tag in tags:
        v=analysis19.scrub(read(R/(tag+'.json')))
        assert v['ticket']==tag and v['live'] and not v['errors'] and not v['game']
        for e in v['events']:
            assert len(e['calls'])==e['engine_events']>0
            for j,c in enumerate(e['calls']):
                assert c['engine']==obj['usage'][pos];pos+=1
                if c['usage']:assert all(c['usage'][n]==c['engine'][n]for n in ['completion_tokens','prompt_tokens'])
                else:
                    assert e['stop']in ('permission','deadline','question')and j==len(e['calls'])-1
                    races.append(dict(tag=tag,turn=e['index'],server=c['engine']['finish'],app=e['stop'],at=c['end_s']))
        data[tag]=v
    assert pos==len(obj['usage'])==len(obj['records'])
    return dict(obj,tags=tags,data=data,terminal_events=races)
def live():
    from plan24 import verify
    plan=verify();jobs=read(OUT/'jobs.json')['cases'];R.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
        setup(Path(folder).resolve(strict=True))
        with svc.st.reserve('main')as host:
            for i,seq in enumerate(plan['order']):
                name=OUT/('block-'+str(i)+'.json')
                if name.exists():continue
                gp=host/('engine'+str(i))
                k=str(91+i)
                prime=dict(files={},catalog={'pages':{}},prompts=['Reply with the one word Ready.'])
                tags=[k+'N']+seq
                assert not gp.exists()and all(not(R/(j+'.json')).exists()for j in tags)
                with svc.serve(gp,'numbers')as z:
                    desk.ACTIVE.clear();desk.ACTIVE.update(z)
                    desk.drv.e.batch(R,dict(jobs,**{k:prime}),tags,True,limit=18)
                    svc.st.idle()
                save(name,reconcile(gp,tags))
                print('Reconciled worker',i,now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:smoke()
