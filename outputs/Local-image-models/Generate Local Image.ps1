param(
 [Parameter(Mandatory=$true)][ValidateSet('photo','wai')][string]$Model,
 [Parameter(Mandatory=$true)][string]$Prompt,
 [int]$Seed=617293,
 [int]$Width=1024,
 [int]$Height=1024,
 [string]$OutputFile
)
$runner=Join-Path $PSScriptRoot 'generate.py'
$arguments=@($runner,$Model,$Prompt,'--seed',$Seed.ToString(),'--width',$Width.ToString(),'--height',$Height.ToString())
if ($OutputFile) { $arguments+=@('--output',$OutputFile) }
& python @arguments
if ($LASTEXITCODE -ne 0) { throw "Image generation failed with exit code $LASTEXITCODE." }
