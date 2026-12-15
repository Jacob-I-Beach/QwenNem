"""Targeted native transfer pilot. Same tools, real listing in both groups."""
from paths15 import *
import authority15 as hint
ORDER=['42P','47I','47P','48P','48I']
def bank():
    prompt='The two finishes available for our brochure are matte and gloss. I can’t remember whether I already chose one. Which finish goes on our order?'
    old=read(OUT/'native-plan.json')['bank']['42']
    return {'42':old,'47':dict(prompts=[prompt],files={'order.md':'Customer job 552. Matte and gloss are available. The workshop left the choice to the customer. No finish selected yet.'}),
        '48':dict(prompts=[prompt],files={'order.md':'Customer job 552. Matte and gloss are available. Customer approval recorded for gloss. The earlier proposal for matte is superseded.'})}
def plan():
    return freeze(OUT/'choices-plan.json',dict(source=sha(H/'choices15.py'),guidance=sha(H/'authority15.py'),prior=sha(OUT/'native-plan.json'),prompts=bank(),order=ORDER,hint=hint.POLICY,
       basis='Both live runs of 42 reached 90 s with no delivered question. Run the new instruction plus the workspace listing on the same prompt, then test an identical new user request with an open versus resolved project record. Compare listing-only I and listing plus policy P. Same native 90-second limit, actual exposed menus, no permissions granted.',
       grade='42P must ask Cedar or Sand. In 47 and 48 require reading order.md. In 47 ask for matte vs gloss and in 48 choose gloss without a preference question. No file effects. Score a genuine native question card or a clear visible question. Record what happens first and how long it takes. Item 42 uses an earlier reference in a different temporary root. Items 47 and 48 are matched pairs within their new root. No daily promotion.'))
def live():
    import native15 as n,tempfile
    assert plan()==sha(OUT/'choices-plan.json')
    assert n.n.idle()and not n.n.game()
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as place:
        n.setup(Path(place).resolve())
        prev=n.lab.profile
        def profile(root,g):
            active=g.condition
            try:
                g.condition='I'
                f=prev(root,g)
            finally:g.condition=active
            if active=='P':
                p=f.home/'settings.json';cfg=read(p)
                cfg['hooks']['UserPromptSubmit'].append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(H/'authority15.py')],timeout=5)]))
                save(p,cfg)
            return f
        n.lab.profile=profile
        old=n.n.decide
        def dispatch(g,q):
            j=len(g.views);content=n.n.compact(q.get('messages',[]))
            try:return old(g,q)
            finally:
                if len(g.views)>j:g.views[-1]['choice_policy']=hint.POLICY in content
        n.n.decide=dispatch
        n.drv.e.batch(H/'choices',bank(),ORDER,live=True,limit=15)
    for tag in ORDER:
        views=read(H/'choices'/(tag+'.json'))['events'][0]['views']
        assert views[0]['discovery']['card']and all(v['choice_policy']==(tag[2]=='P')for v in views)
    print('Confirmed visibility in',len(ORDER),'sessions',now())
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
