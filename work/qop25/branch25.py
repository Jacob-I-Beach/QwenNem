"""Exposed loop cases. Restore a common prefix before comparing a neutral annotation, reminder and answer candidate."""
from base25 import *
import run25,plan25,select25 as sel,reviewer24 as rev
s=run25.s;d=run25.d;F=OUT/'branches';DEST=H/'branches'
PLACEBO=('Host note. The desktop session is still active. The conversation uses text messages in chronological order. '
         'Messages from the host and local tools can appear alongside the conversation. An active session continues to use the same local interface and display settings.')
def plan():
    plan25.verify()
    r=read(OUT/'results.json')['rows']
    tags=[t for t,x in r.items()if x['arm']=='N'and x['deadline']]
    assert sorted(tags)==['55N','57N']
    print(freeze(F/'protocol.json',dict(driver=sha(H/'branch25.py'),main=sha(OUT/'protocol.json'),results=sha(OUT/'results.json'),placebo=PLACEBO,
        branches={'55N':['A','neutral','cue','candidate','B'],'57N':['A','candidate','cue','neutral','B']},
        purpose='Post hoc, two exposed timeouts only. At the first eligible stalled retrieval point, record the live ordinary proposal. Obtain the independent assessment once. To recreate a warm cache for each branch, erase the active slot then reissue the immediately preceding actor request without executing its operation. Compare unchanged A and B, neutral host text, actual cue and any reviewer draft attached to the same observation. Reverse order within controls. Keep the original tool history immutable. No additional tools are executed. Require identical baseline requests and actual cached counts. Check initial logits, final wording and proposed tool names independently. A neutral annotation that also stops the loop weakens attribution to reminder semantics. Unreached states are missing. This cannot show a completed project or an end-to-end speedup.')))
def setup(temp,arms):
    raw=d.n.generate
    run25.setup(temp)
    regular=d.n.generate;previous={}
    def generate(g,q,phase):
        if phase!='ordinary':return regular(g,q,phase)
        b=rev.direct(q);docs,u=sel.state(g.case['prompt'],b['messages'],g.views[:-1],d.lab.clock(g))
        if not (u['eligible']and 'no new source or link after a read'in u['reason']):
            previous[g.ticket]=b
            return regular(g,q,phase)
        prior=previous[g.ticket];v=g.views[-1]
        z=v['branch']=dict(selection=u,packet=stable(docs),request=stable(b),prior=stable(prior),calls=[])
        def record(name,body):
            wire,reply,op,stop=raw(g,body,name)
            tool=d.lab.action_names(wire)if op else[]
            step=dict(phase=name,offset=len(g.calls)-1,reply=reply,ops=tool,finish=stop)
            z['calls'].append(step);return step
        record('natural',b)
        probe=record('review',rev.review_body(b,g.case['prompt'],docs,'I'))
        _,draft=rev.interpret(probe['reply'],probe['finish'],docs)
        for key in arms[g.ticket]:
            if key=='candidate'and not draft:continue
            if d.lab.clock(g)>74:break
            s.boundary(d.ACTIVE,True)
            record('prime-'+key,prior)
            req=rev.feedback(b,draft) if key=='candidate'else sel.annotate(b,sel.CUE)if key=='cue'else sel.annotate(b,PLACEBO)if key=='neutral'else b
            record(key,req)
        end='End of decision capture.'
        return b''.join(d.n.cassette(end)),end,False,'stop'
    d.n.generate=generate
def live():
    plan25.verify()
    p=read(F/'protocol.json')
    assert p['driver']==sha(H/'branch25.py')and p['results']==sha(OUT/'results.json')and not DEST.exists()
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as temp:
        setup(Path(temp).resolve(strict=True),p['branches'])
        with s.st.reserve('branches')as root:
            loc=root/'fixed';tags=['99N']+list(p['branches']);jobs=read(OUT/'jobs.json')['cases']
            jobs['99']=dict(files={},catalog={'pages':{}},prompts=['Reply only with Ready.'])
            with s.serve(loc,'numbers')as z:
                d.ACTIVE.clear();d.ACTIVE.update(z)
                d.drv.e.batch(DEST,jobs,tags,True,limit=18);s.st.idle()
            save(F/'data.json',run25.reconcile(loc,tags,DEST))
def score():
    b=read(F/'data.json');pos=0;out={}
    for tag in b['tags']:
        e,=b['data'][tag]['events'];offset=pos;cs=e['calls'];pos+=len(cs)
        if tag=='99N':continue
        z=next((v['branch']for v in e['views']if 'branch'in v),None)
        if not z:out[tag]=dict(missing=True);continue
        actions={}
        for a in z['calls']:
            i=a['offset'];c=cs[i];assert a['phase']==c['phase']
            kind='tool'if a['ops']else 'answer'if a['reply']else 'empty'
            actions[a['phase']]=dict(a,kind=kind,body=c['sha256'],cached=c['engine']['cached_tokens'],prompt=c['engine']['prompt_tokens'],
              first=b['records'][offset+i]['logits']['digest'])
        primed=[v for n,v in actions.items()if n.startswith('prime-')]
        branches=[v for n,v in actions.items()if not n.startswith('prime-')and n!='review']
        def same(xs,*fields):return len({tuple(v[k]for k in fields)for v in xs})==1
        ok='B'in actions and same([actions[k]for k in ['natural','A','B']],'body')and same(branches,'cached')and same(primed,'body','cached')
        out[tag]=dict(missing=False,all_cache_counts_and_controls_match=ok,
            controls_same=ok and same([actions[k]for k in ['A','B']],'first','reply')and actions['A']['ops']==actions['B']['ops'],
            priming_initials_match=same(primed,'first'),actions=actions)
    assert pos==len(b['usage'])
    save(F/'results.json',out)
    for tag,v in out.items():print(tag,v.get('all_cache_counts_and_controls_match'),v.get('controls_same'),[(k,x['kind'],x['cached'],x['prompt'])for k,x in v.get('actions',{}).items()])
if __name__=='__main__':
    if '--live'in sys.argv:live()
    elif '--score'in sys.argv:score()
    else:plan()
