"""Stage first, verify the new hook chain in a sandbox, then upgrade only the existing opt-in trial."""
from paths7 import *
import sys,copy,shutil,subprocess
LAB=ROOT/'outputs/Qwen4-action-study'
PROFILE=LAB/'trial-profile'
RUNTIME=ROOT/'work/qwen4-media/desktop-runtimes/90f21733c8658581cd'
MODULE=Path('lib/chunks/chunk-5X4BU2Y2.js')
EXPECTED='7c442a62a9e5c6919ec457ad99d64fc6576d03fad655c342d4bc66b354e186c8'
launcher='Open Role Trial.ps1'
SOURCES=('coach.py','queue_hook.py','queue-preload.cjs','trial_hook.py')
manifest='profile-manifest.json'
def prepare():
    stage=HOME/'staged'
    stage.mkdir(exist_ok=True)
    st=stage/'trial-profile';st.mkdir(exist_ok=True)
    assert sha(RUNTIME/MODULE)==EXPECTED
    info=read(LAB/manifest)
    assert info['mode']=='P' and info['hook_sha256']==sha(LAB/'role.py')
    assert sha(PROFILE/'settings.json')==info['candidate_settings_sha256']
    assert sha(LAB/launcher)==info['launcher_sha256']
    assert sha(PROFILE/'QWEN.md')==info['candidate_prompt_sha256']
    cfg=read(PROFILE/'settings.json')
    old=copy.deepcopy(cfg);found=[]
    for group in cfg['hooks']['UserPromptSubmit']:
        for h in group['hooks']:
            args=h.get('args',[])
            if str(LAB/'role.py') in args and args[-1]=='guide':
                found.append(h)
                h['args']=['-I','-B',str(LAB/'trial_hook.py')]
    assert len(found)==1
    pre=copy.deepcopy(found[0])
    cfg['hooks']['PreToolUse'].append(dict(matcher='^(edit|replace|write_file|multi_edit|multiedit|apply_patch|save_memory|mcp__local-notes__save_note|mcp__local_notes__save_note|tool_call)$',hooks=[pre]))
    assert cfg['permissions']==old['permissions'] and cfg['mcpServers']==old['mcpServers']
    save(st/'settings.json',cfg)
    for name in SOURCES:shutil.copyfile(HOME/name,stage/name)
    s=(LAB/launcher).read_text(encoding='utf-8-sig')
    s=s.replace('[switch]$CheckOnly)','[switch]$CheckOnly, [switch]$GuideOnly)')
    old1="if ($CheckOnly) {"
    assert s.count(old1)==1
    s=s.replace(old1,"""if (-not $GuideOnly) {
    foreach ($file in $manifest.turn_components.PSObject.Properties) {
        if ((Get-FileHash -LiteralPath (Join-Path $PSScriptRoot $file.Name) -Algorithm SHA256).Hash -ne $file.Value) { throw "Turn trial file differs from the tested version. Use the ordinary Qwen shortcut." }
    }
}
if ($CheckOnly) {""")
    old2='$env:QWEN_DESKTOP_RUNTIME_DIR = $runtime.Trim()';assert s.count(old2)==1
    s=s.replace(old2,old2+"""
    $env:QWEN_TURN_TRIAL = '0'
    if (-not $GuideOnly) {
        $queueModule = Join-Path $env:QWEN_DESKTOP_RUNTIME_DIR 'lib\\chunks\\chunk-5X4BU2Y2.js'
        if (-not (Test-Path -LiteralPath $queueModule -PathType Leaf) -or (Get-FileHash -LiteralPath $queueModule -Algorithm SHA256).Hash -ne $manifest.module_sha256) {
            throw 'This Desktop build differs from the tested build. Use the ordinary Qwen shortcut or run the trial script with -GuideOnly.'
        }
        $env:QWEN_TURN_TRIAL = '1'
    }""")
    old3="""$env:NODE_OPTIONS = '--require "'+$guard+'"'"""
    assert s.count(old3)==1
    s=s.replace(old3,old3+"""
    if ($env:QWEN_TURN_TRIAL -eq '1') {
        $queueReader = (Join-Path $PSScriptRoot 'queue-preload.cjs').Replace('\\','/')
        $env:NODE_OPTIONS += ' --require "'+$queueReader+'"'
    }""")
    s=s.replace("$ErrorActionPreference = 'Stop'", """$ErrorActionPreference = 'Stop'
function Get-RoleTrialDigest([string]$Path) {
    $algo = [System.Security.Cryptography.SHA256]::Create()
    $stream = [System.IO.File]::OpenRead($Path)
    try { return [System.BitConverter]::ToString($algo.ComputeHash($stream)).Replace('-', '') }
    finally { $stream.Dispose(); $algo.Dispose() }
}""")
    for arg in ('(Join-Path $PSScriptRoot $file.Name)','$entry[0]','$queueModule'):
        s=s.replace('(Get-FileHash -LiteralPath '+arg+' -Algorithm SHA256).Hash','(Get-RoleTrialDigest -Path '+arg+')')
    assert 'Get-FileHash'not in s
    (stage/launcher).write_text(s,encoding='utf-8-sig')
    info.update(mode='turns',plugin='trial_hook.py',candidate_settings_sha256=sha(st/'settings.json'),launcher_sha256=sha(stage/launcher),
      module_sha256=EXPECTED,turn_components={n:sha(stage/n)for n in SOURCES},description='Optional multi-turn teaching and queued-write experiment. Same profile location. GuideOnly restores the earlier behavior for that launch. No ordinary profile changes.')
    save(stage/manifest,info)
    print('Prepared existing trial update. Ordinary app unchanged.')
def publish():
    stage=HOME/'staged';backup=HOME/'prior-profile'
    prior=read(LAB/manifest);meta=read(stage/manifest)
    assert prior['mode']=='P'and sha(PROFILE/'settings.json')==prior['candidate_settings_sha256']and sha(LAB/launcher)==prior['launcher_sha256']
    assert read(OUT/'stage-checks.json')['passed']
    assert sha(RUNTIME/MODULE)==meta['module_sha256']
    for f,expected in meta['turn_components'].items():
        assert sha(stage/f)==expected and (not (LAB/f).exists()or sha(LAB/f)==expected)
    assert sha(stage/'trial-profile/settings.json')==meta['candidate_settings_sha256']and sha(stage/launcher)==meta['launcher_sha256']
    files=[*SOURCES,'trial-profile/settings.json',launcher,manifest]
    for f in ('trial-profile/settings.json',launcher,manifest):
        saved=backup/f;saved.parent.mkdir(parents=True,exist_ok=True)
        if not saved.exists():saved.write_bytes((LAB/f).read_bytes())
        assert saved.read_bytes()==(LAB/f).read_bytes()
    try:
        for f in files:
            dest=LAB/f
            assert dest.resolve().is_relative_to(LAB.resolve())
            tmp=dest.with_name(dest.name+'.stage-7')
            assert not tmp.exists()
            tmp.write_bytes((stage/f).read_bytes());tmp.replace(dest)
        for suffix in ([],['-GuideOnly']):
            subprocess.run(['powershell.exe','-NoProfile','-File',str(LAB/launcher),'-CheckOnly',*suffix],check=True,timeout=15)
    except BaseException:
        for f in ('trial-profile/settings.json',launcher,manifest):
            (LAB/f).write_bytes((backup/f).read_bytes())
        raise
    print('Updated only the optional Role Trial. Its original settings and launcher are preserved.')
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    if sys.argv[1]=='publish':publish()
