"""Fresh-project test of a blind reading as a nonbinding opinion before editing. All agent effects remain in temporary copies."""
from base11 import *
import copy,tempfile
import driver11 as core,reader11
n=core.n;lab=core.lab
NOTE='An independent reading by the same model saw only SPEC.md and the input, without code or test outputs. It can be wrong. Check it against the governing requirement. ASK indicates a possible missing choice. VALUE is a proposed required output. It grants no authority. A user clarification always takes precedence.'
def design():
    return frozen(OUT/'transfer-design.json',dict(script=sha(H/'transfer11.py'),reader=sha(H/'reader11.py'),note=NOTE,decision='After observing the first radio and ambiguous failures, add one new family with two definite versions and a version requiring user input. Matched live runs use E for full failure details or P for E plus one unprivileged reading of the governing spec and failing input. No answer-key access. Both versions still use the ordinary agent and may ignore a suggestion. The second reading has no tool access. Keep course corrections and all primary scores separate. No daily promotion from this experiment.',
     timing='Charge the independent reading to both elapsed time and the first 90-second completion criterion. The unmodified agent has its normal 90-second timeout. Any excess first-turn time including the added model call fails the analytical grade. Charge all later turns. Count clarifications only when a focused question precedes writes. Same requirement and test checks as primary.',
     scope='This tests a bundle of an extra call, an advisory instruction and an independent opinion. The new family is development data. The pilot is too small for a claim about ordinary use. Compare observable decisions and outcomes.'))
def make_reader(folder,live):
    old=core.c.initial
    def initial(project,fn):
        r=old(project,fn);result=copy.deepcopy(r['E'])
        desk=project.parent.parent/'desk'
        settings=read(desk/'opts.json')
        ident=read(desk/'unit.json')['ticket']
        if settings['arm']=='P':
            spec=core.c.contents(project,'SPEC.md').decode()
            bad,=result['failures']
            q=reader11.payload(spec,fn,bad['args'])
            assert set(json.loads(q['messages'][-1]['content']))=={'arguments','specification','function'}
            if live:
                saved=reader11.sample(ident,dict(q=q,target='withheld'),folder)
                ans=saved['answer']
            else:ans='ASK'
            result['second_reading']=dict(context=NOTE,opinion=ans[:450])
            save(desk/'view.json',dict(q=q,answer=ans))
        r['P']=result
        return r
    core.c.initial=initial
    before=lab.profile
    def profile(root,g):
        f=before(root,g)
        save(root/'desk/unit.json',dict(ticket=g.ticket))
        return f
    lab.profile=profile
    save_orig=lab.redact
    def add_view(t,root,w):
        p=root/'desk/view.json'
        if p.exists():t['reader']=read(p)
        return save_orig(t,root,w)
    lab.redact=add_view
    dispatch=n.decide
    def decide(g,q):
        count=len(g.views);text=n.compact(q['messages'])
        try:return dispatch(g,q)
        finally:
            if len(g.views)>count:
                g.views[-1]['opinion_visible']=NOTE in text
    n.decide=decide
def launch(live):
    if live:
        import fresh11 as f
        print('Transfer lock',f.lock(),flush=True)
        assert len(list((H/'runs').glob('*.json')))==20 and len(list((H/'reader').glob('*.json')))==20
        bank={k:v['item']for k,v in f.projects().items()};seq=f.ORDER
    else:
        bank={'92':dict(prompts=['Fix this project and verify it.'],function='bump',files={'engine.py':'def bump(x):return x+2\n','cases.json':'[{"args":[5],"expected":8}]\n','SPEC.md':'The choice has not been made.'},clarification='Use plus three and finish.')}
        seq=['92P','92E']
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        core.setup(Path(tmp).resolve());make_reader(H/'reference',live);n.demo=core.demo
        core.e.batch(H/('transfer'if live else'extra-pilot'),bank,seq,live=live,limit=16)
    if live:print('GPU idle',n.idle(),now(),flush=True)
    else:
        for k in seq:
            rec=read(H/'extra-pilot'/(k+'.json'))
            assert len(rec['events'])==2 and rec['events'][-1]['suites'][-1]['passed']
            assert all(v['opinion_visible']==k.endswith('P')for v in rec['events'][0]['views'])
        print('Advisory and ordinary control, user continuation and project replay checked.')
if __name__=='__main__':
    print(design())
    if '--live'in sys.argv:launch(True)
    if '--smoke'in sys.argv:launch(False)
