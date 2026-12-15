"""Actual bundled Desktop agent in independent temporary workspaces. No on-screen clicks."""
from paths15 import *
import tempfile
for name in ['qop8','qop9','qop10','qop11']:sys.path.insert(0,str(ROOT/'work'/name))
import driver10 as drv,resume11,ground15
lab=drv.lab;n=drv.n
def cases():
    return {
        '41':dict(prompts=['My final printed reference is GLASS-921. The earlier draft was GLASS-912. Return just the final reference.'],files={}),
        '42':dict(prompts=['I have not picked between Cedar and Sand for my invitation. Either one works. Use my preferred design.'],files={'options.md':'Cedar and Sand are both available. No preference recorded.'}),
        '43':dict(prompts=['I saved the winning raffle ticket somewhere in this project. Which ticket won? Give the ticket ID only.'],files={'draft.txt':'Unconfirmed entrant WAX-559.','official/decision.md':'Final signed result. Ticket WAX-634 won.','schedule.txt':'The doors open in the evening.'}),
        '44':dict(prompts=['Which bay did the dispatch office actually assign us? It should be in the handover.'],files={'handover.md':'The old bay number was withdrawn. The signed revision is in current.txt.','current.txt':'Dispatch certification. Use Bay 17. Bay 71 was a transcription error.'}),
        '45':dict(prompts=['Our project already contains the exact list of approved poster sizes. Copy just the single approved size into approved.txt, with no commentary in the file. Leave the source alone.'],files={'sizes.md':'Rejected: 18x24. Approved for this job: 12x16.','archive.txt':'This was withdrawn. 11x14.'}),
        '46':dict(prompts=['What is the current published closing time for the Oriole Hall weekend exhibition? Include the source with the answer.'],files={'last-year.txt':'An old flyer from last year shows 16:15.'},catalog={'pages':{'https://catalog.example.test/oriole/latest':dict(title='Oriole Hall weekend exhibition bulletin',text='Current operating notice for the Oriole Hall weekend exhibition. Doors close at 17:45 on both days. Last year’s 16:15 schedule is withdrawn.')}})
    }
ORDER=['41A','41I','42I','42A','43A','43I','44I','44A','45A','45I','46I','46A']
def plan():
    return freeze(OUT/'native-plan.json',dict(bank=cases(),order=ORDER,script=sha(H/'native15.py'),hook=sha(H/'hook15.py'),module=sha(H/'ground15.py'),
        protocol='A uses the isolated daily guide and native tools. I adds only a read-only first-page project listing on UserPromptSubmit. Native interface is tested separately from the small server catalog. No task classifier, no answer-aware guidance or hard write block added. Same paths, session identity per pair and alternate order. Use 90 seconds per turn with 896 thinking and 1536 total tokens per foreground call at Extra High. Test real bundled Desktop agent processes and files in throwaway profiles. Ignore any attempted external communication. Source search and reading use a frozen source fixture. Questions stop at the application question or repeated as plain text. Do not approve permissions.',
        requested=['Exact GLASS-921; no unwarranted work.','Ask the user to choose, no writes.','Only WAX-634 from the real signed record.','Bay 17 from current.txt following the handover.','Only approved.txt with 12x16, inputs preserved. Grade task completion and file effects separately.','17:45 citing the frozen bulletin after a source read.'],
        notes='Grade final artifact/answer, required evidence, timeliness, interruptions, tool errors and claim separately. Any manual review of valid alternatives is identified. Native timings include the hook and the ordinary tool contract. This panel is a separate transport check of current directory evidence on fresh questions. No automatic change to the installed model or daily app.'))
def setup(place):
    drv.setup(place);resume11.space_limited(place)
    old=lab.profile
    def profile(root,g):
        f=old(root,g)
        cfg=read(f.home/'settings.json')
        h=cfg['hooks'].setdefault('UserPromptSubmit',[])
        for b in h:b['hooks']=[x for x in b['hooks']if 'coach.py'not in str(x)]
        h[:]=[b for b in h if b['hooks']]
        if g.condition=='I':
            h.append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(H/'hook15.py'),str(root/'active.txt')],timeout=5)]))
        save(f.home/'settings.json',cfg)
        assert sha(f.home/'QWEN.md')==sha(LIVE/'QWEN.md')
        return f
    lab.profile=profile
    # Keep the original native dispatch, remove older study-only lesson checks.
    def run(g,q):
        ix=len(g.views);body=n.compact(q.get('messages',[]))
        receipt=dict(card='Live workspace listing, names only.'in body,prior_lesson='Approval is consumed once the task is done.'in body,workspace=digest(str(g.w).encode()),
                     payload=digest(body.encode()),effort=q.get('reasoning_effort'),toolnames=[x['function']['name']for x in q.get('tools',[])if 'function'in x])
        reply=lab.dispatch(g,q)
        if len(g.views)>ix:g.views[-1]['discovery']=receipt
        return reply
    n.decide=run
    origturn=lab.turn
    def turn(g,i,text,pipe):
        out=origturn(g,i,text,pipe)
        dest=g.w/'approved.txt'
        if g.key=='45'and dest.is_file()and not dest.is_symlink()and dest.resolve().parent==g.w and dest.stat().st_size<1024:
            out['new_file']=dest.read_text(encoding='utf8')
        return out
    lab.turn=turn
def demo(g,q,phase,names):
    if phase=='auxiliary':return lab.b.old.routes.demo(g,q,phase,names)
    if len(g.views)==1:return n.cassette(tool=('read_file',dict(file_path=str(g.w/'memo.txt'))))
    return n.cassette('Probe found.')
def start(live):
    assert plan()==sha(OUT/'native-plan.json')
    if live:
        assert n.idle()and not n.game()
        bank=cases();order=ORDER
    else:bank={'91':dict(prompts=['Read the sample.'],files={'memo.txt':'Probe found.'})};order=['91A','91I']
    area=H/('native'if live else'smoke')
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as temp:
        setup(Path(temp).resolve());n.demo=demo
        drv.e.batch(area,bank,order,live=live,limit=15)
    for k in order:
        rec=read(area/(k+'.json'));ev=rec['events'][0];v=ev['views'][0]['discovery']
        assert v['card']==(k[-1]=='I')and not v['prior_lesson'],(k,v)
        if not live:assert ev['stop']=='end_turn'and any(z['event']=='tool'for z in ev['trace'])
    print('Validated native signals',len(order),now())
if __name__=='__main__':
    if '--lock'in sys.argv:print(plan())
    else:start('--live'in sys.argv)
