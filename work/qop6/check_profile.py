"""Disposable agent with the staged candidate and a scripted local gateway. Never use the user's chat."""
from base import *
import bridge,role,threading,sys
n=bridge.n
def main():
    path=OUT/'trial-profile'
    manifest=read(OUT/'profile-manifest.json')
    assert manifest['mode']=='P' and sha(path/'settings.json')==manifest['candidate_settings_sha256']
    assert sha(OUT/'role.py')==manifest['hook_sha256']==sha(HERE/'role.py')
    assert sha(path/'QWEN.md')==manifest['candidate_prompt_sha256']
    default=ROOT/'outputs/Qwen4-local/state/qwen-desktop-profile'
    assert sha(default/'settings.json')==manifest['source_settings_sha256'] and sha(default/'QWEN.md')==manifest['source_prompt_sha256']
    base=read(default/'settings.json');trial=read(path/'settings.json')
    assert base['permissions']==trial['permissions']
    assert trial['mcpServers']['local_workbench']['env']['QWEN_HOME']==str(path)
    assert str(path/'notebook')in trial['mcpServers']['local-notes']['args']
    sub=trial['hooks']['UserPromptSubmit']
    assert sum('--fixture'in h.get('args',[])for g in sub for h in g['hooks'])==0
    assert sum('guide'in h.get('args',[])for g in sub for h in g['hooks'])==1
    n.nt.BASE=path
    n.JOBS={'97':dict(prompt='What color is the afternoon sky on the test card? The card says orange.',files={},notes={},docs={})}
    result={}
    def check(g,q,phase):
        assert phase=='ordinary'
        text=n.compact(q['messages'])
        assert text.count('Identify the outcome they want now.')==1
        assert role.PREFIX not in text
        result.update(one_role_instruction=True,no_action_records=True)
        return b''.join(n.cassette('Orange.')),'Orange.',False,'stop'
    n.generate=check
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=False;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            r=n.run_one(g,'97A')
            assert r['completed']and not r['errors']and not r['changed_files']and r['final']=='Orange.'
        finally:g.shutdown();th.join(4)
    assert result and sha(default/'settings.json')==manifest['source_settings_sha256']
    result.update(profile_pinned=True,permissions_preserved=True,disposable_native_agent=True,ordinary_window_launched=False,live_inference=False,source_profile_unchanged=True,
        scope='Fresh profile copy with test-only local providers and stub reply. Verified the staged guide reached one model request. The visible window, user history, mobile browser, and ordinary memory were not part of this smoke check.')
    save(OUT/'profile-test.json',result)
    print(result)
if __name__=='__main__':main()
