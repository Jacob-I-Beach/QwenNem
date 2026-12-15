param([ValidateSet('Start','Open','Stop')][string]$Action = 'Open',
      [ValidateRange(1024,1048576)][int]$ContextTokens = 135168,
      [ValidateRange(0,65536)][int]$ParkedCacheMiB = 4096,
      [switch]$RefreshMediaOnDesktopLaunch)
$ErrorActionPreference = 'Stop'
$base = $PSScriptRoot
$exe = Join-Path $base 'runtime\rustingstrata.exe'
$stateDir = Join-Path $base 'state'
$pidFile = Join-Path $stateDir 'server-process.json'
$url = 'http://127.0.0.1:8097'
$weight = 'models\Qwen4-35B-A3B-abliterated-UD-IQ4_XS-00001-of-00002.gguf'
$projector = 'models\mmproj-BF16.gguf'
$server = $null
if (Test-Path -LiteralPath $pidFile) {
    $record = Get-Content -LiteralPath $pidFile -Raw | ConvertFrom-Json
    $candidate = Get-Process -Id $record.id -ErrorAction SilentlyContinue
    if ($candidate -and $candidate.Path -eq $exe -and $candidate.StartTime.ToUniversalTime().Ticks -eq $record.ticks) {
        $server = $candidate
    }
}
if ($Action -eq 'Stop') {
    if ($server) {
        Stop-Process -Id $server.Id -ErrorAction Stop
        $server.WaitForExit(10000) | Out-Null
    }
    return
}
if ($RefreshMediaOnDesktopLaunch -and $server -and -not (Get-Process -Name 'qwen-code-desktop' -ErrorAction SilentlyContinue)) {
    # A Desktop window can close while its separately owned text server stays
    # up. Migrate the old 8 MiB HTTP limit on the next idle, fresh launch.
    $canRefresh = $false
    try {
        $processInfo = Get-CimInstance -ClassName Win32_Process -Filter "ProcessId = $($server.Id)" -ErrorAction Stop
        if ($processInfo.CommandLine -and $processInfo.CommandLine -notmatch '(?:^|\s)--max-body\s+64(?:\s|$)') {
            $stats = Invoke-RestMethod -Uri ($url + '/api/stats') -TimeoutSec 2 -ErrorAction Stop
            $health = Invoke-RestMethod -Uri ($url + '/health') -TimeoutSec 2 -ErrorAction Stop
            $canRefresh = $health.status -eq 'ok' -and $null -ne $health.waiting -and $health.waiting -eq 0 -and
                          $null -ne $stats.busy -and $stats.busy -eq 0
        }
    } catch { Write-Verbose 'Keeping the existing backend while its activity cannot be verified.' }
    if ($canRefresh) {
        $server.Kill()
        if (-not $server.WaitForExit(10000)) { throw 'The previous local model server is still shutting down.' }
        $server = $null
    }
}
if (-not $server) {
    if (-not (Test-Path -LiteralPath (Join-Path $base $weight) -PathType Leaf) -or
        -not (Test-Path -LiteralPath (Join-Path $base $weight.Replace('00001-of','00002-of')) -PathType Leaf)) {
        throw 'Both SC117 UD-IQ4_XS model shards are required in the models folder.'
    }
    # Windows can briefly list a listener owned by PID 0 after the previous
    # server exits. Probe the address itself before starting a new process.
    $portReady=$false
    for ($attempt=0; $attempt -lt 40; $attempt++) {
        $probe=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,8097)
        try { $probe.Server.ExclusiveAddressUse=$true; $probe.Start(); $portReady=$true }
        catch [Net.Sockets.SocketException] { if (-not (Test-Path -LiteralPath $pidFile)) { throw } }
        finally { $probe.Stop() }
        if ($portReady) { break }
        Start-Sleep -Milliseconds 750
    }
    if (-not $portReady) { throw 'Another listener is still using port 8097.' }
    [IO.Directory]::CreateDirectory($stateDir) | Out-Null
    [IO.Directory]::CreateDirectory((Join-Path $stateDir 'slots')) | Out-Null
    $mcpPath = Join-Path $stateDir 'mcp.json'
    if (-not (Test-Path -LiteralPath $mcpPath)) { [IO.File]::WriteAllText($mcpPath, '{"mcpServers":{}}') }
    $env:STRATA_NO_UPDATE_CHECK = '1'
    $env:STRATA_NVRTC = Join-Path $base 'runtime\nvrtc64_130_0.dll'
    $env:PATH = (Join-Path $base 'runtime') + ';' + $env:PATH
    $cli = @('serve','--backend','cuda','--gpu','--model',$weight,'--mmproj',$projector,'--models-dir','models',
             '--addr','127.0.0.1:8097','--max-body','64','--ctx',$ContextTokens.ToString(),'--cache-ram',$ParkedCacheMiB.ToString(),'--kv','q8','--threads','8',
             '--chunk','2048','--mtp','1','--vram-margin','512','--think','false',
             '--alias','qwen4-local','--mcp','state\mcp.json','--slot-save-path','state\slots',
             '--usage-log','state\usage.json')
    $server = Start-Process -FilePath $exe -ArgumentList $cli -WorkingDirectory $base -WindowStyle Hidden -PassThru `
                            -RedirectStandardOutput (Join-Path $stateDir 'server.out.log') `
                            -RedirectStandardError (Join-Path $stateDir 'server.err.log')
    [pscustomobject]@{id=$server.Id;ticks=$server.StartTime.ToUniversalTime().Ticks} |
        ConvertTo-Json | Set-Content -LiteralPath $pidFile -Encoding Ascii
}
if ($Action -eq 'Open') {
    Write-Host 'Loading local Qwen4. The chat page will open when the server is ready.'
    $deadline = [DateTime]::UtcNow.AddMinutes(6)
    do {
        $server.Refresh()
        if ($server.HasExited) { throw ('Model startup stopped. See ' + (Join-Path $stateDir 'server.err.log')) }
        try { $health = Invoke-RestMethod -Uri ($url + '/health') -TimeoutSec 2 } catch { $health = $null }
        if ($health -and $health.status -eq 'ok') { Start-Process $url; return }
        Start-Sleep -Milliseconds 750
    } while ([DateTime]::UtcNow -lt $deadline)
    Write-Host "Model startup is still in progress. Open $url when ready."
}
