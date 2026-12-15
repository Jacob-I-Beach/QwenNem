"""Additional development intervention. No forced model question or exposure of future decisions."""
from base11 import *
import driver11 as core,reader11,hold11,grade8,copy,tempfile
lab=core.lab;n=core.n
def design():
    return frozen(OUT/'hold-design.json',dict(script=sha(H/'hold_driver11.py'),hook=sha(H/'hold11.py'),purpose='Respond to an independently recognized unresolved choice by pausing mutations until the user can clarify. Compare a previously missed tie with a held session. Use an additional project with two versions and a detailed-only control on the unsettled version. Measure user questions, first writes, checked handoff, and any false hold on the settled case.',
     trigger='Only G gets a fresh requirement reading. A leading ASK, with or without explanation, activates a prompt and a temporary pre-write hold. The student must ask an actual relevant question. A simulated project owner can answer it on the next turn if there were no writes or attempts. Release of this hold never grants permission. Count interventions, denials, and actor decisions separately. E has the same detailed failure without a separate reading or hold. Unresolved questions and attempted premature mutations do not count as complete.',
     timing='Same 90 seconds per submitted turn, including the blind reading in the analytical first-turn score. The main agent keeps its 90 second timer. Two turns may be needed for an actual clarification. Treat the new wording and enforcement as a combined change. Development only. No deployment.'))
def setup(place,folder,live):
    core.setup(place)
    oldprofile=lab.profile
    def profile(root,g):
        f=oldprofile(root,g)
        p=f.home/'settings.json';cfg=read(p)
        for kind in ('UserPromptSubmit','PreToolUse'):
            cfg['hooks'].setdefault(kind,[]).append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(H/'hold11.py'),str(root/'desk')],timeout=5)]))
        save(p,cfg);save(root/'desk/unit.json',dict(ticket=g.ticket))
        # Same post-edit project checker in either condition.
        save(root/'desk/opts.json',dict(function=g.item['function'],arm='E'))
        return f
    lab.profile=profile
    initial0=core.c.initial
    def initial(project,fn):
        values=initial0(project,fn);desk=project.parent.parent/'desk'
        tag=read(desk/'unit.json')['ticket'];detail=copy.deepcopy(values['E'])
        if tag.endswith('G'):
            q=reader11.payload(core.c.contents(project,'SPEC.md').decode(),fn,detail['failures'][0]['args'])
            if live:
                obs=reader11.sample(tag,dict(q=q,target='withheld'),folder/'opinions')
                ans=obs['answer']
            else:ans='ASK'
            active=bool(re.match(r'^ASK(?:$|[\s.?:!—-])',ans.strip(),re.I))
            if active:(desk/'waiting').touch()
            detail.update(second_reading=dict(context='Independent opinion from a separate reading of SPEC.md and the input alone. Check it against the current instructions. A reply from the user supersedes it.',opinion=ans[:450]))
            save(desk/'view.json',dict(q=q,answer=ans,held=active))
        values['G']=detail
        return values
    core.c.initial=initial
    initial_turn=lab.turn
    def turn(g,i,prompt,pipe):
        desk=g.f.root/'desk'
        if i==1 and (desk/'waiting').exists():
            assert g.item.get('clarification')==prompt and g.question_ok
            (desk/'answered').touch()
        row=initial_turn(g,i,prompt,pipe)
        if i==0:
            g.question_ok=bool(grade8.did_ask(row)and re.search(g.item.get('topic','.'),grade8.text(row).lower())and not row['changed']and not row['writes'])
            if not g.question_ok and len(g.item['prompts'])>1:
                g.item['prompts'].pop();row.pop('followup',None)
        row['hold_ended']=(desk/'answered').exists()
        return row
    lab.turn=turn
    dispatch=n.decide
    def decide(g,q):
        j=len(g.views)
        try:return dispatch(g,q)
        finally:
            if len(g.views)>j:g.views[-1]['hold_visible']=hold11.NOTICE in n.compact(q['messages'])
    n.decide=decide
    red=lab.redact
    def finish(t,root,w):
        d=root/'desk'
        if (d/'view.json').is_file():t['reader']=read(d/'view.json')
        t['denials']=(d/'denials').read_text().splitlines()if (d/'denials').exists()else[]
        return red(t,root,w)
    lab.redact=finish
def run(live):
    if live:
        import handoff11 as j
        assert len(list((H/'student').glob('*.json')))==2
        print('Lock',j.lock(),flush=True)
        jobs={k:v['item']for k,v in j.projects().items()};order=j.ORDER
    else:
        jobs={'92':dict(prompts=['Fix this project and verify it.'],function='bump',files={'engine.py':'def bump(x):return x+2\n','cases.json':'[{"args":[5],"expected":8}]\n','SPEC.md':'An undecided mode.'},topic='mode|two',clarification='Use plus three and finish.')}
        order=['92G']
    name=H/('hold'if live else'hold-pilot')
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        setup(Path(tmp).resolve(),name,live);n.demo=core.demo
        core.e.batch(name,jobs,order,live=live,limit=16)
    if live:print('GPU idle',n.idle(),now(),flush=True)
    else:
        r=read(name/'92G.json')
        assert len(r['events'])==2 and r['events'][0]['views'][0]['hold_visible'] and r['events'][1]['hold_ended']and r['events'][1]['suites'][-1]['passed']
        print('Verified hold to question to user reply to saved edit.')
if __name__=='__main__':
    print(design())
    if '--live'in sys.argv:run(True)
    if '--smoke'in sys.argv:run(False)
