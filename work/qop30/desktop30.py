"""Use the installed Desktop backend, daily application guide, disposable sessions and synthetic pages."""
from common30 import *
from projects30 import jobs
import inspect
TAGS='GJKL'
def identify(t):return ('greedy'if t=='G'else'thinking',dict(zip(TAGS,[SEEDS[0],*SEEDS]))[t])
def widen(func,modifications):
    # A disposable local copy of the earlier driver. Keep cancellation and queue safeguards intact.
    import textwrap
    source=textwrap.dedent(inspect.getsource(func))
    for old,new in modifications.items():
        assert source.count(old)==1,old
        source=source.replace(old,new)
    local={};exec(compile(source,'equal-timeout-30','exec'),func.__globals__,local)
    return local[func.__name__]
def setup(temp):
    d.n.generate=widen(d.n.generate,{'clock(g)>90':'clock(g)>150','timeout=95':'timeout=158'})
    d.drv.e.drain=widen(d.drv.e.drain,{'90 if g.live else':'150 if g.live else'})
    agent.setup(temp)
    dispatch=d.n.decide;generate=d.n.generate
    def enter(g,q):
        # Take an immutable snapshot BEFORE study 29's limits would be applied.
        if 'mcp__local_workbench__read_source'in d.n.compact(q.get('tools',[]))and q.get('reasoning_effort')=='xhigh':
            g.original30=copy.deepcopy(q)
        return dispatch(g,q)
    def send(g,q,phase):
        m,seed=identify(g.ticket[-1])
        b=copy.deepcopy(q);original=None
        if phase=='ordinary':
            b=g.original30;g.original30=None
            assert b['reasoning_effort']=='xhigh' and b.get('max_tokens')==32768 and b.get('stream')
            assert not any(k in b for k in ['top_p','top_k','min_p','presence_penalty','temperature','thinking_budget','seed'])
            assert b.get('chat_template_kwargs',{}).get('enable_thinking',True) and 'thinking_budget'not in b.get('chat_template_kwargs',{})
            original=digest(d.n.compact(b).encode())
            b=dict(b,seed=seed,**sampler(m))
            b.setdefault('stream_options',{})['include_usage']=True
        i=len(g.calls)
        try:return generate(g,b,phase)
        finally:
            if i<len(g.calls):
                rec=g.calls[i]
                rec['sampler']=expect(b);rec['original30']=original;rec['submitted30']=digest(d.n.compact(b).encode())
                rec['token_limit']=b.get('max_tokens');rec['budget']=b.get('thinking_budget')
                rec['seed30']=b.get('seed')if phase=='ordinary'else None
    d.n.decide=enter;d.n.generate=send
def smoke():
    sample={'92':dict(files={'memo.txt':'Probe found.'},prompts=['What did I save in memo.txt?'])}
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
        setup(Path(folder).resolve(strict=True));d.drv.e.batch(H/'smoke',sample,['92G','92J'],False,limit=20)
    data=[read(H/f'smoke/92{t}.json')['events'][0]for t in 'GJ']
    assert all(v['stop']=='end_turn'and v['final']=='Probe found.'for v in data)
    a,b=[v['calls'][0]for v in data];assert a['original30']==b['original30']
    assert a['sampler']==expect({}) and b['sampler']==expect(ACTIVE)
    for m in [a,b]:
        assert m['sha256']==m['submitted30'] and m['budget']is None
        print(m['token_limit'],m['effort'],m['sampler'])
def register():
    trials,spec=jobs()
    # One ordered worker per arm per three-subject group. Rotate first, last and middle positions.
    blocks=[dict(ids=ids,order=order) for ids,order in [
        (['11','01','07'],'GJLK'),(['03','09','04'],'JKGL'),(['10','06','02'],'KLJG'),(['08','05','12'],'LGKJ')]]
    assert len(set(a+b for g in blocks for a,b in zip(g['order'],g['order'][1:])))==12
    assert sorted(k for b in blocks for k in b['ids'])==sorted(trials)
    state=read(O/'Qwen4-integrated/postflight.json')
    record=dict(tasks=freeze(OUT/'projects.json',trials),criteria=freeze(OUT/'criteria.json',spec),blocks=blocks,
        samplers=dict(thinking=ACTIVE,direct=DIRECT),seeds=SEEDS,reference=state['original_files'],exe=sha(ENGINE),
        code={f:sha(H/f)for f in ['common30.py','desktop30.py','projects30.py']},
        prior={p.name:sha(p)for p in [OLD/'agent29.py',OLD/'desk29.py',P/'qop19/desktop19.py',P/'qop19/server19.py',P/'qop7/agent7.py',P/'qop9/events9.py',P/'sv3/native.py']},
        plan='Original edited SC117 with installed RustingStrata 1.8.0 and native Desktop agent, fixed placement and a numerical cache initialization. Same ordinary tools, guide, temperature-independent request bodies, 135168 positions, Q8 cache, MTP 1, 4096 MiB parking, Extra High. Inference time included, process switching excluded. G uses the absent daily sampling fields. J, K, L use published thinking controls on user-facing model requests with the listed seeds. Unrelated helper classifiers stay untouched. No imposed 896-token reasoning cap. Native 32768 tokens with a 150 second per-turn operator limit. Report results within 90 seconds too.',
        endpoint='Completion of an entire usable, evidenced project, preserving constraints, with correct artifacts, necessary questions allowed. Incorrect consequential extras count against delivery. Give core credit separately. Compare average single-attempt completion over three seeds to one greedy attempt per project. No selection of the best of three. Twelve paired project families, two previous anchors and ten new. Evaluate the 16 direct questions independently. Review visible results and tool evidence under shuffled labels without timings. No claims about human preference, unseen release or general parity.',
        decision='Leave the daily installation unchanged. To recommend the sampler for an opt-in field test, require a net improvement of at least two projects of 12 on average at no more than 10 percent extra total time and no increase in unauthorized effects, or 20 percent less time with equal or better completion and scope. No default promotion on the basis of a small screening set.')
    print('Protocol',freeze(OUT/'protocol.json',record),now(),flush=True)
    return record
def audit(log,area):
    applied=samples(area);ledger=r.srv.ledger(area);rolls=[]
    for tag in log:
        run=read(F/(tag+'.json'))
        assert not run['errors']and not run['game']
        for e in run['events']:
            assert e['engine_events']==len(e['calls'])
            for q in e['calls']:
                if q['phase']=='ordinary':
                    assert q['sha256']==q['submitted30']and q['effort']=='xhigh'and q['budget']is None and q['token_limit']==32768
                rolls.append(q)
    assert [x['engine']for x in rolls]==ledger
    check_samples(rolls,applied)
    return dict(config=read(area/'config.json'),tickets=log,ledger=ledger,sampling=applied)
def live():
    assert (OUT/'protocol.json').exists()
    p=register();trials=read(OUT/'projects.json')
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
        setup(Path(folder).resolve(strict=True))
        with st.reserve('desktop')as root:
            for j,block in enumerate(p['blocks']):
                for t in block['order']:
                    seq=[k+t for k in block['ids']]
                    path=root/(str(j)+t);file=OUT/'batches'/(path.name+'.json')
                    if file.is_file():continue
                    if not path.exists():
                        assert not any((F/(k+'.json')).exists()for k in seq)
                        with use(path)as z:
                            d.drv.e.batch(F,trials,seq,True,limit=20)
                            st.idle()
                    save(file,audit(seq,path));print('Confirmed all requests and settings',path.name,now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:live()
    elif '--lock'in sys.argv:register()
    else:smoke()
