param([string]$Workspace = (Join-Path $PSScriptRoot 'workspace'), [switch]$FromPhone)
$ErrorActionPreference = 'Stop'
$desktopExe = Join-Path $env:LOCALAPPDATA 'Qwen Code Desktop\qwen-code-desktop.exe'
if (-not (Test-Path -LiteralPath $desktopExe -PathType Leaf)) { throw "Qwen Code Desktop was not found at $desktopExe" }
if (-not (Test-Path -LiteralPath $Workspace -PathType Container)) { throw "Workspace not found: $Workspace" }
$helper = Join-Path $PSScriptRoot 'tools\qwen_host.py'
[void](Start-Process -FilePath 'C:\Python314\pythonw.exe' -ArgumentList @('-I','-B',('"'+$helper+'"'),'run') -WindowStyle Hidden -PassThru)
if (-not $FromPhone) {
    & 'C:\Python314\python.exe' -I -B $helper claim-local
}
$lifecycle = [Threading.Mutex]::new($false, 'Local\QwenLocalDesktopLifecycle-v1')
$entered = $false
try {
    try { $entered = $lifecycle.WaitOne([TimeSpan]::FromMinutes(6)) }
    catch [Threading.AbandonedMutexException] { $entered = $true }
    if (-not $entered) { throw 'Another Qwen launch is still starting.' }
    $profileRuntime = & 'C:\Python314\python.exe' -I -B (Join-Path $PSScriptRoot 'tools\desktop_runtime.py')
    if ($LASTEXITCODE -ne 0 -or -not $profileRuntime) { throw 'The local Desktop runtime could not be prepared.' }
    $env:QWEN_DESKTOP_RUNTIME_DIR = $profileRuntime.Trim()
    & (Join-Path $PSScriptRoot 'Qwen4.ps1') -Action Start -RefreshMediaOnDesktopLaunch
    $deadline = [DateTime]::UtcNow.AddMinutes(6)
    $ready = $false
    do {
        try { $ready = (Invoke-RestMethod -Uri 'http://127.0.0.1:8097/health' -TimeoutSec 2).status -eq 'ok' } catch {}
        if (-not $ready) { Start-Sleep -Milliseconds 750 }
    } until ($ready -or [DateTime]::UtcNow -gt $deadline)
    if (-not $ready) { throw 'The local model did not become ready on port 8097.' }

    $env:QWEN_HOME = Join-Path $PSScriptRoot 'state\qwen-desktop-profile'
    $env:QWEN_DESKTOP_WORKSPACE = (Resolve-Path -LiteralPath $Workspace).Path
    $env:QWEN_DESKTOP_DISABLE_UPDATES = '1'
    $env:QWEN_USAGE_STATISTICS_ENABLED = 'false'
    $env:QWEN_TELEMETRY_ENABLED = 'false'
    $env:QWEN_CODE_MODELS_DEV_REFRESH = 'off'
    $env:QWEN_CODE_DISABLE_PRECONNECT = '1'
    $env:QWEN_CODE_SKIP_UPDATE_CHECK_ONCE = '1'
    $env:OPENAI_API_KEY = 'local-placeholder'
    $env:OPENAI_BASE_URL = 'http://127.0.0.1:8097/v1'
    $env:OPENAI_MODEL = 'qwen4-local'
    $env:QWEN_LOCAL_DESKTOP = '1'
    $env:QWEN_LOCAL_ROUTE_LOG = Join-Path $env:QWEN_HOME 'local-connections.jsonl'
    $guard = (Join-Path $PSScriptRoot 'tools\loopback-only.cjs').Replace('\','/')
    $env:NODE_OPTIONS = '--require "' + $guard + '"'
    [void](Start-Process -FilePath $desktopExe -WorkingDirectory $env:QWEN_DESKTOP_WORKSPACE -WindowStyle Normal -PassThru)
} finally {
    if ($entered) { $lifecycle.ReleaseMutex() }
    $lifecycle.Dispose()
}
