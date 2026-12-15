"""Validate the staged or installed bridge using the native daemon with scripted responses. Only test reference calls."""
from install8 import *
import sourcecheck8,tempfile,threading,re
sys.path.insert(0,str(ROOT/'work/qop7'))
import connected
def check(livepath):
    import runner8
    a=connected.lab;n=a.n
    assert sha(livepath/'online8.py')==sha(H/'online8.py')
    info=read(livepath/MANIFEST)
    cfg=read(livepath/SETTINGS)
    normal=read(APP/'state/qwen-desktop-profile/settings.json')
    assert cfg['permissions']==normal['permissions']
    assert cfg['mcpServers']['local_workbench']['args'][-1]==str(TRIAL/'online8.py')
    assert info['candidate_settings_sha256']==sha(livepath/SETTINGS)
    for f,x in info['turn_components'].items():assert sha(livepath/f)==x
    results=sourcecheck8.package_check(livepath,False)
    n.nt.BASE=livepath/'trial-profile'
    connected.HOME=livepath
    connected.setup()
    def profile(root,g):
        f=a.b.Trial(root,g)
        p=f.home/'settings.json';c=read(p)
        for kind in ('PreToolUse','UserPromptSubmit'):
            for block in c['hooks'][kind]:
                for h in block['hooks']:
                    if h.get('args',[])[-1:]==[str(TRIAL/'trial_hook.py')]:h['args'][-1]=str(livepath/'trial_hook.py')
        c['mcpServers']['local_workbench']['args']=['-I','-B',str(livepath/'online8.py')]
        shutil.copyfile(H/'starting.sqlite3',f.home/'public-references.sqlite3')
        save(p,c);return f
    a.profile=profile
    def canned(g,q,phase,names):
        if g.key!='91':return a.replay(g,q,phase,names)
        if 'respond_in_schema'in names:return a.b.old.routes.demo(g,q,phase,names)
        if len(g.views)==1:
            full='mcp__local_workbench__read_source'
            args={'url':sourcecheck8.bank8.LIVE,'focus':'Mars year Earth days','offline_only':True}
            return n.cassette(tool=(full,args)if full in names else('tool_call',dict(name=full,arguments=args)))
        return n.cassette('Offline reference check complete.')
    n.demo=canned
    seen=[]
    old=n.generate
    def intercept(g,q,phase):
        if phase=='ordinary':
            b=n.compact(q['messages']);seen.append((('Approval is consumed once' if info['evidence_lesson']=='C'else'Decide what evidence can change the answer.')in b, 'offline_only'in n.compact(q.get('tools',[]))))
        return old(g,q,phase)
    n.generate=intercept
    folder=H/('installed'if livepath==TRIAL else 'staged');folder.mkdir(exist_ok=True)
    tasks={'91':dict(files={},prompts=['Use the offline source test.']),
       '92':dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Edit the test file.'],mid=dict(when='write',text='Stop the change.')),
       '95':dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Read and edit toy.txt.'])}
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=False;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for k,t in tasks.items():
                record=a.session(g,k+'Q',t,folder)
                assert not record['errors']
                if k=='91':
                    results['offline_result']=any('local_index'in str(e.get('value'))and '687'in str(e.get('value')) for e in record['events'][0]['trace'] if e['event']=='tool')
                    assert results['offline_result']
                else:
                    assert record['files']['toy.txt']==('seed' if k=='92'else'tree')
                    if k=='92':assert record['mid']['original_state']==record['mid']['before_model_saw']
        finally:g.shutdown();th.join(3)
    assert seen and all(all(z)for z in seen),seen
    results.update(manifest=sha(livepath/MANIFEST),ok=True,ordinary_profile_hash=sha(APP/'state/qwen-desktop-profile/settings.json'),
        limitations='Checks used the native agent, a disposable profile copy and scripted responses. Provider paths pointed at the checked files. Live user window, phone and daily conversations were untouched. No model inference or personal media.')
    save(OUT/('installed-check.json'if livepath==TRIAL else 'staged-check.json'),results);print(results)
if __name__=='__main__':check(TRIAL if sys.argv[1]=='installed'else STAGE)
