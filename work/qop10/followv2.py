"""Fresh live checks of the paired question and transfer of the installation. No new permission votes."""
from trialqa10 import *
import tasks10,recovery9,grade8,ast,judge10
JOBS={'02':tasks10.TASKS['02'],
      '17':dict(prompts=['Why is the average of 5 and 10 not 8, even though rounding gives 8? Put a working helper in midpoint.py. Define midpoint(a, b) to return the exact midpoint as a number for ordinary small integers, without rounding it. Check the saved function.'],files={})}
ORDER=['02T','17C','02C']
def lock():
    return frozen(OUT/'follow-v2-design.json',dict(prior=sha(OUT/'follow-design.json'),preflight='Before any follow-up inference the planned second task showed that a calculation constraint was treated as a file restriction. Preserved initial design and changed this rule before running. All three follow-ups are development only.',script=sha(H/'followv2.py'),filter=sha(H/'filtered10.py'),fixture=sha(H/'trialqa10.py'),manifest=sha(STAGE/MAN),scope=sha(STAGE/SCOPE),guest=sha(STAGE/GUEST),jobs=JOBS,sequence=ORDER,
        aim='Development diagnostic. Retry original blocked request with the two coaching prompts in the revised optional profile and one fresh mixed task under previous coaching. Test real observation and saving with the transient workspace receipt. A focused synthetic workbench uses the same public Python sites as before. Original model permissions remain in place for the new checker. Same live budgets. This is not a clean effect estimate. No retroactive credit or pooled score.',
        assess='Record exact scope, saved code, independent executable cases, native delivery, answered question, whether the agent tested the saved code, and permission boundaries separately. For pair_exact try empty, equal, unequal and one-pass inputs. For midpoint test odd and even sums and negative numbers.'))
def run(where):
    print('Stage QA',read(OUT/'stage-intent.json')['controls'],flush=True)
    assert len(list((H/'runs').glob('*.json')))==28
    assert sha(where/MAN)==read(OUT/'follow-v2-design.json')['manifest']
    prepare(where);recovery9.install()
    profile=lab.profile
    def new(root,g):
        f=profile(root,g)
        config=read(f.home/'settings.json')
        config['mcpServers']['local_workbench']['args']=['-I','-B',str(H/'filtered10.py'),str(where),g.item.get('catalog',{}).get('mode','blank')]
        if g.condition=='T':
            config['hooks']['UserPromptSubmit'].append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(H/'coach10.py')],timeout=5)]))
        save(f.home/'settings.json',config)
        return f
    lab.profile=new
    redact=lab.redact
    def savefiles(t,root,w):
        for name in ('paired.py','midpoint.py'):
            p=w/name
            if p.is_file()and not p.is_symlink()and p.resolve().parent==w and p.stat().st_size<=8192:
                t['files'][name]=p.read_text(encoding='utf8')
        return redact(t,root,w)
    lab.redact=savefiles
    orig=n.decide
    def dispatch(g,q):
        if 'Approval is consumed once' in n.compact(q['messages']):
            val='Match initiative to the user'in n.compact(q['messages'])
            assert val==(g.condition=='T')
        return orig(g,q)
    n.decide=dispatch
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=True;th=e.threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            folder=H/'follow';folder.mkdir(exist_ok=True)
            for tag in ORDER:
                if (folder/(tag+'.json')).exists():continue
                if (H/'pause').exists():break
                lab.b.old.check_resources()
                x=lab.session(g,tag,JOBS[tag[:2]],folder)
                assert not x['errors']and not x['game'] and all(v['engine_events']==len(v['calls'])for v in x['events'])
                print('Recovery',tag, list(x['files']),x['events'][0]['stop'],flush=True)
        finally:g.shutdown();th.join(3)
    assert n.idle()
    print('GPU done',now(),flush=True)
if __name__=='__main__':
    print(lock(),flush=True)
    if '--live'in sys.argv:run(STAGE)
