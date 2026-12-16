"""Controlled continuation diagnostic. No operation proposed after the first passage can execute."""
from base25 import *
import run25,reviewer24 as rev,select25 as sel,plan25
s=run25.s;d=run25.d;F=OUT/'reuse';DEST=H/'replay'
def plan():
    plan25.verify()
    base=read(LAST/'forks/design-v2.json')
    tasks={k:dict(files={},catalog=j['catalog'],prompts=j['prompts'][:1],order=j['contrast'])for k,j in base['jobs'].items()}
    order=[tag[:2]+'N'for tag in base['order']]
    assert len(order)==6
    print(freeze(F/'protocol.json',dict(cases=tasks,order=order,driver=sha(H/'reuse25.py'),main=sha(OUT/'protocol.json'),historical=sha(LAST/'forks/decisions.json'),
        design='These six decisions are exposed in the prior live study. The baseline and interventions count only as proposals. After obtaining the first primary passage, sample a continuation on its natural warm prefix. Get a short opinion, then erase the active slot before each of four branches. Request the same baseline bytes, cue and candidate in alternating order if an opinion exists, and the same baseline bytes again. Keep parked history and daily capacity, never execute the proposals. Require identical baseline body, identical actual cached input count and fixed placement before counting matched repeats. Compare first-token fingerprints, proposed operation family and visible text separately. Natural versus reset remains a different-cache sensitivity. Reselection of an additional tool is not necessarily a failure. No deployment, no speed claim.')))
def setup(tmp):
    raw=d.n.generate
    run25.setup(tmp)
    normal=d.n.generate
    def generate(g,q,phase):
        if phase!='ordinary':return normal(g,q,phase)
        direct=rev.direct(q);docs=rev.extract(q['messages'])
        if not docs:return normal(g,q,phase)
        view=g.views[-1];m=view['diagnostic']=dict(packet=stable(docs),original=stable(direct),decisions=[])
        def call(name,b,reset=True):
            if reset and g.live:s.boundary(d.ACTIVE,True)
            w,reply,op,finish=raw(g,b,name)
            choices=d.lab.action_names(w)if op else[]
            entry=dict(request=stable(b),name=name,actions=choices,reply=reply,finish=finish,slot_cleared=reset,offset=len(g.calls)-1)
            m['decisions'].append(entry)
            return entry
        call('natural',direct,False)
        report=call('assessment',rev.review_body(direct,g.case['prompt'],docs,'I'),False)
        result,answer=rev.interpret(report['reply'],report['finish'],docs)
        m['decision']=result
        call('reset-A',direct)
        for kind in g.item['order']:
            if kind=='cue':call(kind,sel.annotate(direct,sel.CUE))
            elif answer:call(kind,rev.feedback(direct,answer))
        call('reset-B',direct)
        # A bytes stream closes the native session without committing any branch output.
        end='Decision capture finished.'
        return b''.join(d.n.cassette(end)),end,False,'stop'
    d.n.generate=generate
def live():
    plan25.verify();p=read(F/'protocol.json')
    assert p['driver']==sha(H/'reuse25.py') and p['main']==sha(OUT/'protocol.json')
    assert not DEST.exists() and all((OUT/f'worker-{i}.json').is_file()for i in range(4))
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as temp:
        setup(Path(temp).resolve(strict=True))
        with s.st.reserve('replay')as root:
            loc=root/'fixed';tags=['99N']+p['order'];items=p['cases']
            items['99']=dict(files={},prompts=['Reply only with Ready.'],catalog={'pages':{}})
            with s.serve(loc,'numbers')as z:
                d.ACTIVE.clear();d.ACTIVE.update(z)
                d.drv.e.batch(DEST,items,tags,True,limit=18)
                s.st.idle()
            save(F/'data.json',run25.reconcile(loc,tags,DEST))
def evaluate():
    b=read(F/'data.json');plan=read(F/'protocol.json')
    summary={};i=0
    for t in b['tags']:
        e,=b['data'][t]['events'];calls=e['calls'];start=i;i+=len(calls)
        if t=='99N':continue
        rec=next((v['diagnostic']for v in e['views']if 'diagnostic'in v),None)
        if rec is None or not rec['decisions']or rec['decisions'][-1]['name']!='reset-B':
            summary[t[:2]]=dict(matched=False,missing=True,stop=e['stop']);continue
        outcomes={}
        for z in rec['decisions']:
            ix=z['offset'];q=calls[ix];y=q['engine'];assert q['phase']==z['name']
            action='tool'if z['actions']else'defer'if z['reply'].strip().upper().startswith('CONTINUE')else'answer'if z['reply']else'none'
            outcomes[z['name']]=dict(z,body=q['sha256'],cache=y['cached_tokens'],n=y['prompt_tokens'],first=b['records'][start+ix]['logits']['digest'],read_s=y['prefill_ms']/1000,action=action)
        a,c,h=(outcomes[n]for n in ['reset-A','reset-B','natural'])
        assert a['body']==c['body']==h['body']
        def cmp(z,w):return dict(same_cache=z['cache']==w['cache'],same_class=z['action']==w['action'],same_tokens_start=z['first']==w['first'],same_output=z['reply']==w['reply']and z['actions']==w['actions'])
        summary[t[:2]]=dict(matched=a['cache']==c['cache'],arms=outcomes,reset_pairs=cmp(a,c),natural_vs_reset=cmp(h,a))
    assert i==len(b['records'])
    save(F/'results.json',summary)
    print([(k,{z:(q['action'],q['cache'])for z,q in v.get('arms',{}).items()},v.get('reset_pairs'))for k,v in summary.items()])
if __name__=='__main__':
    if '--live'in sys.argv:live()
    elif '--score'in sys.argv:evaluate()
    else:plan()
