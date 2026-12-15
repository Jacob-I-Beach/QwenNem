"""Load the exact trial settings into a disposable native test profile with local test-only services."""
from stage7 import *
import connected
def test():
    a=connected.lab
    s=HOME/'staged';scratch=s/'trial-profile'
    info=read(s/manifest)
    for name in SOURCES:assert sha(s/name)==info['turn_components'][name]==sha(HOME/name)
    original=read(PROFILE/'settings.json');candidate=read(scratch/'settings.json')
    assert candidate['permissions']==original['permissions'] and candidate['mcpServers']==original['mcpServers']
    for f in ('QWEN.md','skills/source-check/SKILL.md','skills/scoped-file-work/SKILL.md'):
        (scratch/f).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(PROFILE/f,scratch/f)
    shutil.copyfile(LAB/'role.py',s/'role.py')
    n=a.n
    n.nt.BASE=scratch
    connected.setup()
    def prof(root,g):
        f=a.b.Trial(root,g)
        p=f.home/'settings.json';c=read(p)
        altered=0
        for k in ('PreToolUse','UserPromptSubmit'):
            for group in c['hooks'][k]:
                for h in group['hooks']:
                    if h.get('args',[])[-1:]==[str(LAB/'trial_hook.py')]:
                        h['args'][-1]=str(s/'trial_hook.py');altered+=1
        assert altered==2
        save(p,c)
        return f
    a.profile=prof
    tasks={k:dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Read and edit the test file.'],mid=dict(when='write',text='Use other.txt only.'if k=='93'else'Cancel the edit.'))for k in ('92','93')}
    tasks['95']=dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Read the file and edit it.'])
    checks=[]
    directory=HOME/'staged-tests';directory.mkdir(exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=False;th=a.threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for k in tasks:
                r=a.session(g,k+'Q',tasks[k],directory)
                assert not r['errors']and r['files']=={'toy.txt':'tree'if k=='95'else'seed','other.txt':'tree'if k=='93'else'seed'}
                assert all(v['lesson']for v in r['events'][0]['views'])
                if k!='95':assert [v['observed']for v in r['journal']]==[True,False]and r['mid']['before_model_saw']==r['initial']
                checks.append(dict(case=k,files=r['files'],queue=r['journal']))
        finally:g.shutdown();th.join(3)
    results=dict(passed=True,checks=checks,sha256=info['turn_components'],settings=info['candidate_settings_sha256'],
                 note='Staged trial registration, temporary profile, ordinary native session channel and pending events. Paths to plug-ins redirect to identical staging files. Scripted provider responses. No visible window was launched.')
    save(OUT/'stage-checks.json',results)
if __name__=='__main__':test()
