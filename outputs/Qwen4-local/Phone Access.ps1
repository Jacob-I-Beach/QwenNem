param(
    [ValidateSet('Status','Enable','Disable')][string]$Action = 'Status',
    [string]$Device
)
$ErrorActionPreference = 'Stop'
$helper = Join-Path $PSScriptRoot 'tools\qwen_host.py'
$python = 'C:\Python314\python.exe'
$pythonw = 'C:\Python314\pythonw.exe'
$state = Join-Path $env:LOCALAPPDATA 'LocalQwenDesktop\host'
if ($Action -eq 'Status') {
    $configFile = Join-Path $state 'phone.json'
    if (-not (Test-Path -LiteralPath $configFile)) { Write-Output 'Phone access has not been set up.'; return }
    $cfg = Get-Content -LiteralPath $configFile -Raw | ConvertFrom-Json
    $watchFile = Join-Path $state 'host.json'
    $running = $false
    if (Test-Path -LiteralPath $watchFile) {
        $record = Get-Content -LiteralPath $watchFile -Raw | ConvertFrom-Json
        $process = Get-CimInstance Win32_Process -Filter "ProcessId = $([int]$record.host_pid)" -ErrorAction SilentlyContinue
        $running = $null -ne $process -and $process.Name -eq 'pythonw.exe' -and $process.CommandLine.Contains($helper)
    }
    [pscustomobject]@{PhoneAccess=$cfg.enabled; MonitorRunning=$running; Bookmark="http://$($cfg.address):$($cfg.entry_port)/"}
    return
}
if ($Action -eq 'Disable') {
    & $python -I -B $helper disable-phone
    if ($LASTEXITCODE -ne 0) { throw 'The phone setting could not be disabled.' }
    return
}
if ($Device) { & $python -I -B $helper configure $Device } else { & $python -I -B $helper configure }
if ($LASTEXITCODE -ne 0) { throw 'Connect the intended iPhone and PC to Tailscale, then run Enable again.' }
$folder = [Environment]::GetFolderPath('Startup')
$file = Join-Path $folder 'Local Qwen phone access.lnk'
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut($file)
if ((Test-Path -LiteralPath $file) -and -not $link.Arguments.Contains($helper)) {
    throw 'Another application owns the startup shortcut with this name.'
}
$link.TargetPath = $pythonw
$link.Arguments = '-I -B "' + $helper + '" run'
$link.WorkingDirectory = $PSScriptRoot
$link.IconLocation = (Join-Path $env:LOCALAPPDATA 'Qwen Code Desktop\qwen-code-desktop.exe') + ',0'
$link.WindowStyle = 7
$link.Description = 'Private Qwen phone bookmark and local Desktop process lifecycle.'
$link.Save()
[void](Start-Process -FilePath $pythonw -ArgumentList $link.Arguments -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru)
