"""Matched single-turn Desktop comparison. Fixed membership and isolated loopback inference. No key in agent context."""
from paths21 import *
import desktop19 as desk,service19 as s,analysis19 as redact,policy21 as pol,tempfile,copy,collections,threading
st=s.st;st.ROOT_BENCH=W
PRIME=dict(prompts=['Reply with the single word Ready and do nothing else.'],files={})
def setup(root):
    desk.install(root)
    gen=desk.n.generate
    def generate(g,q,phase):
        if phase!='ordinary':return gen(g,q,phase)
        arm=g.condition;user=g.case['prompt'];receipt=g.views[-1]
        assert arm in 'ABC'and q['reasoning_effort']=='xhigh'and q['thinking_budget']==896 and q['max_tokens']==1536
        sources=pol.observations(q)
        first=len(g.views)==1
        was_high=False if first else g.views[-2]['routing']['high']
        start=desk.lab.clock(g)
        on,why=pol.decision(arm,user,sources,was_high,start)
        meta=receipt['routing']=dict(preset=arm,initial_input=digest(enc(q)),visible_observations=len(sources),evidence_hash=digest(enc(sources)),
            initial=first,high=on,escalated=on and not was_high and not first,reason=why,at=start,start_call=len(g.calls))
        data=copy.deepcopy(q)
        if not on:
            data.update(reasoning_effort='none')
            data.pop('thinking_budget',None)
            data['chat_template_kwargs']['enable_thinking']=False
        x=gen(g,data,phase)
        if arm!='C'or on:return x
        wire,txt,op,finish=x
        # Do not issue another request after a tool proposal, an operator question or a change of state.
        why=pol.malformed(user,txt,finish)
        if not why or op or '?' in txt or g.cancel:return x
        past=[t for v in g.views[:-1]for t in v.get('actions',[])]
        whitelist={'glob','list_directory','read_file','grep_search','tool_search','mcp__local_workbench__read_source','mcp__local_workbench__search_sources','mcp__local_workbench__workspace_inventory','mcp__local_workbench__compute_check','mcp__local-notes__search_notes'}
        if set(past)-whitelist or desk.lab.clock(g)>60:
            meta['declined_retry']=why;return x
        meta.update(escalated=True,high=True,retry=why,draft=txt,draft_finish=finish,retry_at=desk.lab.clock(g))
        return gen(g,q,'retry')
    desk.n.generate=generate
def postcheck(folder,tags,dest):
    obj=s.inspect(folder)
    data={};j=0
    for tag in tags:
        row=redact.scrub(read(dest/(tag+'.json')))
        assert not row['errors'] and not row['game']
        e,=row['events'];assert len(e['calls'])==e['engine_events'] and e['calls']
        for c in e['calls']:
            assert c['engine']==obj['usage'][j],(tag,j)
            if c['usage']:assert all(c['usage'][q]==c['engine'][q]for q in ('prompt_tokens','completion_tokens'))
            else:assert c['engine']['finish']=='cut'
            j+=1
        data[tag]=row
    assert j==len(obj['usage'])==len(obj['records'])
    obj.update(tags=tags,data=data)
    return obj
def smoke():
    import contextlib
    pol.tests()
    items={'91':dict(prompts=['Read the sample.'],files={'memo.txt':'Probe found.'})}
    paths=H/'smoke'
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as d:
        setup(Path(d).resolve(strict=True))
        desk.drv.e.batch(paths,items,['91A','91B','91C'],False,limit=15)
        cases=[read(paths/('91'+k+'.json'))['events'][0]for k in 'ABC']
        for x in cases:assert x['final']=='Probe found.'and x['stop']=='end_turn'and not x['changed']
        assert len({x['views'][0]['routing']['initial_input']for x in cases})==1
        assert [x['calls'][0]['effort']for x in cases]==['xhigh','none','none']
        assert cases[1]['calls'][0]['sha256']==cases[2]['calls'][0]['sha256']
        save(OUT/'smoke.json',dict(effort=[x['calls'][0]['effort']for x in cases],same_initial=True,reader=True,synthetic=True,driver=sha(H/'driver21.py'),policy=sha(H/'policy21.py')))
        print('Matched cold controls passed.')
def live():
    import design21
    design21.verify()
    jobs=read(OUT/'inputs.json')['tasks'];order=read(OUT/'protocol.json')['blocks']
    dest=H/'receipts';dest.mkdir(exist_ok=True)
    marker=H/'host-only'/'profile-root'
    if not marker.exists():
        marker.parent.mkdir(exist_ok=True)
        marker.write_text(tempfile.mkdtemp(prefix='run-'),encoding='utf8')
    user=Path(marker.read_text('utf8')).resolve(strict=True)
    assert user.parent==Path(tempfile.gettempdir()).resolve() and re.fullmatch(r'run-[a-z0-9_-]{8}',user.name) and not list(user.iterdir())
    setup(user)
    with st.reserve('main')as root:
        for bi,seq in enumerate(order):
            result=OUT/('block-'+str(bi)+'.json')
            if result.exists():continue
            label=f'set{bi}';p=root/label;primer=f'{91+bi}A'
            tags=[primer]+seq
            assert not p.exists() and not any((dest/(x+'.json')).exists()for x in tags)
            with s.serve(p,'numbers')as z:
                desk.ACTIVE.clear();desk.ACTIVE.update(z)
                desk.drv.e.batch(dest,dict(jobs,**{primer[:2]:PRIME}),tags,True,limit=15)
                st.idle()
            save(result,postcheck(p,tags,dest))
            print('Reconciled block',bi+1,now(),flush=True)
    if user.is_dir() and not list(user.iterdir())and user.resolve()==user and not os.path.isjunction(user):user.rmdir()
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:smoke()
