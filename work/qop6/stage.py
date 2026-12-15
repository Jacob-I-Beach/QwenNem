"""Prepare one opt-in profile for manual experiments. No changes to ordinary Desktop state."""
from base import *
import shutil,copy,sys
from adapter import install_in_copy
import focus_lab
APP=ROOT/'outputs/Qwen4-local'
DAILY=APP/'state/qwen-desktop-profile'
def build(mode):
    assert mode in ('P','E','F')
    assert sha(APP/'runtime/rustingstrata.exe')==read(OUT/'protocol.json')['host']['backend']
    assert sha(DAILY/'QWEN.md')==read(OUT/'protocol.json')['host']['profile']
    p=OUT/'trial-profile'
    p.mkdir(exist_ok=True)
    for d in ('notebook','conversations','workspace'):(p/d).mkdir(exist_ok=True)
    cfg=read(DAILY/'settings.json')
    assert set(cfg)=={'$version','model','security','privacy','telemetry','modelProviders','mcpServers','permissions','hooks'}
    assert set(cfg['security']['auth'])=={'selectedType'}
    assert set(cfg['mcpServers'])=={'workspace_checks','local-notes','local_images','local_workbench'}
    assert cfg['model']['baseUrl']=='http://127.0.0.1:8097/v1' and cfg['model']['name']=='qwen4-local'
    allowed=copy.deepcopy(cfg['permissions'])
    providers=cfg['modelProviders']['openai']
    assert all(v['baseUrl'] in ('http://127.0.0.1:8097/v1','http://127.0.0.1:18187/v1')and not v.get('apiKey')for v in providers)
    # This profile tests only the ordinary student and its plug-in.
    cfg['modelProviders']={'openai':[v for v in providers if v['id']=='qwen4-local']}
    assert len(cfg['modelProviders']['openai'])==1
    cfg['model']['reasoningEffort']='xhigh'
    args=cfg['mcpServers']['local-notes']['args'];args[args.index('--directory')+1]=str(p/'notebook')
    cfg['mcpServers']['local_workbench'].setdefault('env',{})['QWEN_HOME']=str(p)
    cfg['memory']={'enableManagedAutoMemory':False,'enableAutoDream':False,'enableAutoSkill':False,'maxAgentTurns':0}
    probe='focus.py'if mode=='F'else 'role.py'
    source=HERE/probe
    if mode=='F':assert sha(source)==read(OUT/'focus-lock.json')['sha256']
    else:assert sha(source)==read(OUT/'candidate-lock.json')['mechanism'][probe]
    if mode=='F':cfg=focus_lab.hook(cfg,OUT/probe,sys.executable)
    else:cfg=install_in_copy(cfg,OUT/probe,mode)
    assert cfg['permissions']==allowed
    assert 'qwen-desktop-profile'not in json.dumps(cfg) and '--fixture' not in json.dumps(cfg)
    assert not any((p/x).is_symlink()for x in ['settings.json','QWEN.md'])
    expected={(p/'QWEN.md'):(DAILY/'QWEN.md').read_bytes(),OUT/probe:source.read_bytes(),
        p/'settings.json':(json.dumps(cfg,indent=2,ensure_ascii=False)+'\n').encode()}
    for skill in ('source-check','scoped-file-work'):
        name=Path('skills')/skill/'SKILL.md'
        expected[p/name]=(DAILY/name).read_bytes()
    for path,buf in expected.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        assert path.resolve().is_relative_to(OUT.resolve())
        if path.exists():assert path.read_bytes()==buf,path
        else:path.write_bytes(buf)
    # Reuse the local product launcher, changing only the profile wiring and its checks.
    src=APP.parent/'Qwen4-tool-catalog/Open Catalog Desktop.ps1'
    text=src.read_text(encoding='utf-8-sig')
    word="Join-Path $PSScriptRoot 'profile'";assert word in text
    text=text.replace(word,"Join-Path $PSScriptRoot 'trial-profile'")
    text=text.replace('candidate-manifest.json','profile-manifest.json')
    text=text.replace("'support.zip'","'"+probe+"'").replace('support_zip_sha256','hook_sha256')
    text=text.replace('Catalog profile, prompt, dependencies','Role trial profile, prompt, plug-in').replace('catalog shortcut','role trial shortcut')
    text=text.replace('    $work = Join-Path $profileRoot \x27workspace\x27','    $work = Join-Path $env:LOCALAPPDATA \x27QwenRoleTrial\\workspace\x27')
    text=text.replace('$env:QWEN_HOME = $profileRoot','$env:QWEN_HOME = $profileRoot\n    $env:QWEN_CONVERSATIONS_DIR = Join-Path $profileRoot \x27conversations\x27')
    assert 'QWEN_CONVERSATIONS_DIR' in text and 'QwenRoleTrial' in text
    launcher=OUT/'Open Role Trial.ps1'
    launcher.write_text(text,encoding='utf-8-sig')
    (OUT/'Open Role Trial.cmd').write_bytes(('@echo off\r\npowershell.exe -NoProfile -File "%~dp0Open Role Trial.ps1"\r\nif errorlevel 1 pause\r\n').encode('ascii'))
    save(OUT/'profile-manifest.json',dict(mode=mode,source_settings_sha256=sha(DAILY/'settings.json'),source_prompt_sha256=sha(DAILY/'QWEN.md'),
        candidate_settings_sha256=sha(p/'settings.json'),candidate_prompt_sha256=sha(p/'QWEN.md'),hook_sha256=sha(OUT/probe),
        launcher_sha256=sha(launcher),plugin=probe,description='Experimental opt-in Desktop profile, isolated notes and conversations. No activation during staging. The same model service is shared with ordinary Qwen. Use CheckOnly to verify wiring.'))
    print('Staged isolated',mode,'permissions unchanged')
if __name__=='__main__':build(sys.argv[1])
