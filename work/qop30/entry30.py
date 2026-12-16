"""Create a separate optional launch entry locally. Never replace settings or stop Desktop."""
from preview30 import *
def compose():
    target=prepared();v=read(H/'preview-info.json')
    original=APP/'Start Local Qwen Desktop.ps1'
    s=original.read_text('utf-8-sig')
    assert s.startswith('param(')and s.count('$env:QWEN_DESKTOP_RUNTIME_DIR = $profileRuntime.Trim()')==1
    s=s.split('\n',1)[1].replace('$PSScriptRoot','$base')
    pre=r"""param([switch]$CheckOnly)
$ErrorActionPreference='Stop'
$lab = (Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.FullName
$base = Join-Path $lab 'outputs\Qwen4-local'
$Workspace = Join-Path $base 'workspace'
$FromPhone = $false
$preview = Join-Path $lab 'work\qwen4-media\desktop-runtimes\@TARGET@'
$stock = Join-Path $lab 'work\qwen4-media\desktop-runtimes\@SOURCE@'
function Test-SamplingFile([string]$File,[string]$Digest) {
    $reader = [System.IO.File]::OpenRead($File)
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try { $actual = [System.BitConverter]::ToString($algorithm.ComputeHash($reader)).Replace('-','') }
    finally { $reader.Dispose(); $algorithm.Dispose() }
    if ($actual -ne $Digest) { throw 'Desktop has changed. Use the normal Qwen shortcut until the preview is rebuilt.' }
}
Test-SamplingFile (Join-Path $base 'Start Local Qwen Desktop.ps1') '@HASH_LAUNCH@'
Test-SamplingFile (Join-Path $stock '@PROVIDER@') '@HASH_STOCK@'
Test-SamplingFile (Join-Path $preview '@PROVIDER@') '@HASH_NEW@'
Test-SamplingFile (Join-Path $preview 'manifest.json') '@HASH_MANIFEST@'
if ($CheckOnly) { Write-Output 'Preview checks passed.'; exit 0 }
if (Get-Process -Name 'qwen-code-desktop' -ErrorAction SilentlyContinue) { throw 'Quit the open Qwen Code Desktop window first. The normal app was left running.' }
if (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'busy.flag')) { throw 'A comparison is running. Wait until the 4060 is free.' }
"""
    for key,val in [('TARGET',target.name),('SOURCE',STOCK.name),('PROVIDER',str(PROVIDER)),('HASH_LAUNCH',v['launcher']),('HASH_STOCK',v['stock']),('HASH_NEW',v['new']),('HASH_MANIFEST',v['manifest'])]:
        pre=pre.replace('@'+key+'@',val)
    s=s.replace('$env:QWEN_DESKTOP_RUNTIME_DIR = $profileRuntime.Trim()',"""if ($profileRuntime.Trim() -ne $stock) {throw 'Daily runtime revision changed. Please use the regular shortcut.'}
    $env:QWEN_DESKTOP_RUNTIME_DIR = $preview""")
    output=H/'Start Sampling Preview.ps1'
    output.write_text(pre+s,encoding='utf-8-sig',newline='\r\n')
    wrapper=H/'Try official sampling.cmd'
    body=f'@echo off\r\nif /I "%~1"=="-CheckOnly" (powershell.exe -NoProfile -File "{output}" -CheckOnly) else (powershell.exe -NoProfile -File "{output}")\r\nif errorlevel 1 pause\r\n'
    wrapper.write_bytes(body.encode())
    return wrapper
def test():
    p=compose()
    q=subprocess.run([os.environ['COMSPEC'],'/d','/c','call',str(p),'-CheckOnly'],input=b'\r\n',capture_output=True,timeout=45,creationflags=subprocess.CREATE_NO_WINDOW)
    print(q.stdout.decode('utf8',errors='replace')[:250],q.stderr.decode('utf8',errors='replace')[:350])
    assert q.returncode==0 and b'Preview checks passed' in q.stdout
if __name__=='__main__':test()
