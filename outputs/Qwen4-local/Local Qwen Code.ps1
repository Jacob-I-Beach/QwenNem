param([string]$Prompt, [string]$RouteLog, [ValidatePattern('^fixture-[a-z0-9]{8,20}$')][string]$FixtureName)
$ErrorActionPreference='Stop'
$cli=Join-Path $PSScriptRoot 'qwen-code\cli.js'
$guard=Join-Path $PSScriptRoot 'tools\loopback-only.cjs'
$workspace=Join-Path $PSScriptRoot 'workspace'
[IO.Directory]::CreateDirectory($workspace) | Out-Null
if ($FixtureName) {
    $workspace=Join-Path $workspace $FixtureName
    if (-not $Prompt -or -not (Test-Path -LiteralPath (Join-Path $workspace 'ISSUE.md') -PathType Leaf)) { throw 'A prepared coding fixture and prompt are required.' }
}
& (Join-Path $PSScriptRoot 'Qwen4.ps1') -Action Start
$ready=$false
for ($i=0;$i -lt 120;$i++) {
    try { $h=Invoke-RestMethod -Uri 'http://127.0.0.1:8097/health' -TimeoutSec 2; if ($h.status -eq 'ok') { $ready=$true; break } } catch {}
    Start-Sleep -Seconds 1
}
if (-not $ready) { throw 'The local Qwen4 server is still loading.' }
$env:QWEN_USAGE_STATISTICS_ENABLED='false'
$env:QWEN_TELEMETRY_ENABLED='false'
$env:QWEN_CODE_MODELS_DEV_REFRESH='off'
$env:QWEN_CODE_DISABLE_PRECONNECT='1'
$env:QWEN_CODE_SKIP_UPDATE_CHECK_ONCE='1'
$env:QWEN_CODE_DISABLE_CRON='1'
$env:QWEN_CODE_DISABLE_LSP='1'
$env:QWEN_HOME=Join-Path $PSScriptRoot 'state\qwen-code-profile'
[IO.Directory]::CreateDirectory($env:QWEN_HOME) | Out-Null
$settings=Join-Path $env:QWEN_HOME 'settings.json'
if (-not (Test-Path -LiteralPath $settings)) {
    [IO.File]::WriteAllText($settings,'{"privacy":{"usageStatisticsEnabled":false},"telemetry":{"enabled":false,"logPrompts":false},"model":{"catalogRefresh":false},"mcpServers":{}}')
}
$env:OPENAI_API_KEY='local-placeholder'
$env:OPENAI_BASE_URL='http://127.0.0.1:8097/v1'
$env:NODE_OPTIONS='--require "'+$guard.Replace('\','/')+'"'
if ($RouteLog) { $env:QWEN_LOCAL_ROUTE_LOG=[IO.Path]::GetFullPath($RouteLog) }
$options=@('--auth-type','openai','--openai-api-key','local-placeholder','--openai-base-url','http://127.0.0.1:8097/v1',
           '--model','qwen4-local','--telemetry=false','--core-tools',
           'list_directory','read_file','glob','grep_search','write_file','edit',
           'mcp__workspace_checks__list_checks','mcp__workspace_checks__check_artifact','mcp__workspace_checks__review_claim','--exclude-tools',
           'run_shell_command','web_fetch','web_search','read_mcp_resource','agent','send_message','--approval-mode','default')
if ($Prompt) {
    $options+=@('--chat-recording=false','--output-format','stream-json','--max-session-turns','9','--max-wall-time','6m',
                '--allowed-tools','read_file','list_directory','mcp__workspace_checks__list_checks','mcp__workspace_checks__check_artifact','mcp__workspace_checks__review_claim')
    if ($FixtureName) { $options+=@('edit','write_file') }
    $options+=@('--prompt',$Prompt)
}
Push-Location -LiteralPath $workspace
try { & node --expose-gc $cli @options; $status=$LASTEXITCODE }
finally { Pop-Location }
exit $status
