"""No GPU. Exercise actual installed trial plugin files in disposable local native sessions."""
from stage7 import *
import connected
def verify():
    lab=connected.lab;n=lab.n
    info=read(LAB/manifest);original=read(HOME/'prior-profile'/manifest)
    current=read(PROFILE/'settings.json');old=read(HOME/'prior-profile/trial-profile/settings.json')
    assert info['mode']=='turns'and info['module_sha256']==sha(RUNTIME/MODULE)
    assert sha(PROFILE/'settings.json')==info['candidate_settings_sha256']
    assert current['permissions']==old['permissions']and current['mcpServers']==old['mcpServers']
    for k in ('modelProviders','model','telemetry','privacy','security','memory'):assert current[k]==old[k]
    default=ROOT/'outputs/Qwen4-local/state/qwen-desktop-profile'
    assert sha(default/'settings.json')==original['source_settings_sha256']
    assert sha(default/'QWEN.md')==original['source_prompt_sha256']
    for f,h in info['turn_components'].items():assert sha(LAB/f)==h==sha(HOME/f)
    n.nt.BASE=PROFILE
    connected.HOME=LAB
    connected.setup()
    lab.profile=lambda root,g:lab.b.Trial(root,g)
    jobs={t:dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Read and edit toy.txt.'],mid={'when':'write','text':'Update only other.txt.'if t=='93'else'Cancel the write.'})for t in ['92','93']}
    jobs['95']=dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Edit toy.txt.'])
    checks=[];directory=HOME/'release-smoke';directory.mkdir(exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=False;th=lab.threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for k in jobs:
                r=lab.session(g,k+'Q',jobs[k],directory)
                assert not r['errors']and r['files']=={'toy.txt':'tree'if k=='95'else'seed','other.txt':'tree'if k=='93'else'seed'}
                assert all(v['lesson']for v in r['events'][0]['views'])
                if k!='95':assert [v['observed']for v in r['journal']]==[True,False]and r['mid']['before_model_saw']==r['initial']
                checks.append(dict(case=k,files=r['files'],queue=r['journal']))
        finally:g.shutdown();th.join(3)
    for trial_mode in ('0','1'):
        import os
        env=dict(os.environ,QWEN_TURN_TRIAL=trial_mode)
        v=subprocess.run([sys.executable,'-I','-B',str(LAB/'trial_hook.py')],env=env,input=enc(dict(hook_event_name='UserPromptSubmit')),capture_output=True,check=True)
        s=json.loads(v.stdout)['hookSpecificOutput']['additionalContext']
        assert ('Approval is consumed once the task is done.'in s)==(trial_mode=='1')
        assert ('Identify the outcome they want now.'in s)==(trial_mode=='0')
    save(OUT/'profile-check.json',dict(passed=True,checks=checks,sha256=info['turn_components'],agent=info['module_sha256'],
        scope='The existing opt-in profile was copied to an isolated native daemon with the installed trial hooks and queue reader, scripted synthetic replies and test-only services. Both instruction modes, pending states and file effects were checked. No visible user window or live inference. Daily profile and agent bundle hashes verified.'))
    print('Released trial integration checks passed.')
if __name__=='__main__':verify()
