# Local Windows session picker. Uses existing launchers. It never edits a profile or stops a process.
[CmdletBinding()]
param([switch]$VerifyOnly,[switch]$RenderSamples)
$ErrorActionPreference='Stop'
$Root=(Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.FullName
$Out=Join-Path $Root 'outputs'
$Work=Join-Path $Root 'work'
$Daily=Join-Path $Out 'Qwen4-local'
$PsExe=Join-Path $PSHOME 'powershell.exe'
$PyExe='C:\Python314\python.exe'
$AppExe=Join-Path $env:LOCALAPPDATA 'Qwen Code Desktop\qwen-code-desktop.exe'
$Original='SC117  ·  Qwen4 35B'
$Regular='Shared with Daily and Sampling'
$Library=@(
 [pscustomobject]@{Id='base';Name='Daily';Group='Chat';Short='Regular settings';Title='Everyday assistant';Kind='QWEN CODE DESKTOP';Blurb='The familiar local assistant. Pick this for routine work or to go back to the original settings after trying Sampling.';Weights=$Original;History=$Regular;Tools='Current workbench and WebFetch';Tip='Your normal shortcuts still open this setup. Use the in-chat effort menu separately.';File='outputs\Qwen4-local\Start Local Qwen Desktop.ps1';Need='outputs\Qwen4-local\tools\desktop_runtime.py'}
 [pscustomobject]@{Id='sample';Name='Sampling';Group='Chat';Short='The conversation preview';Title='More varied responses';Kind='QWEN CODE DESKTOP   /   PREVIEW';Blurb='The same weights as Daily, with a different way of choosing each token. Try this for a longer conversation. Two runs can give different answers.';Weights=$Original;History=$Regular;Tools='Current workbench and WebFetch';Tip='Use Extra High to match our comparison. Choose Daily next time to switch back.';File='work\qop30\Start Sampling Preview.ps1';Need='work\qwen4-media\desktop-runtimes\sampler-1e90253a1502bcb64\manifest.json'}
 [pscustomobject]@{Id='role';Name='Role Trial';Group='Chat';Short='Experimental tool guidance';Title='Practice with tools';Kind='QWEN CODE DESKTOP   /   TRIAL';Blurb='Try the action guidance and experimental tools for file work, interrupted edits and checking results. File edits are real.';Weights=$Original;History='Separate trial profile and workspace';Tools='Trial workbench and action hooks';Tip='Use a test project. This profile has its own instructions and conversations.';File='outputs\Qwen4-action-study\Open Role Trial.ps1';Need='outputs\Qwen4-action-study\trial-profile\settings.json'}
 [pscustomobject]@{Id='web';Name='Sampling + Web';Group='Chat';Short='Planned comparison';Title='Full-page research';Kind='NEXT EXPERIMENT   /   UNAVAILABLE';Blurb='Would combine Sampling with batch search and a reader for looking up sections, tables and exact links within a saved page.';Weights=$Original;History='Isolated comparison planned';Tools='New web reader, staged separately';Tip='The standalone reader was checked. The combined assistant has not been tested or enabled.';File=$null;Need=$null}
 [pscustomobject]@{Id='r1';Name='R1';Group='Lab';Short='Student in Desktop';Title='First weight experiment';Kind='QWEN CODE DESKTOP   /   STUDENT';Blurb='Open an experimental copy of Desktop with the R1 weights. The accompanying terminal manages the model. Leave it open until you quit Desktop.';Weights='SC117 with the R1 edit';History='Separate student profile';Tools='Student Desktop tools';Tip='The R numbers mark experiments. Later numbers do not mean a better daily assistant.';File='outputs\Qwen4-weight-transfer\student.py';Need='outputs\Qwen4-weight-transfer\candidate\mixer.q8'}
 [pscustomobject]@{Id='r2';Name='R2';Group='Lab';Short='Source choice';Title='Isolate a weight change';Kind='STANDALONE TERMINAL';Blurb='Try the R2 edit on a short question. Each message starts fresh. Use this to compare a first response without the Desktop app.';Weights='SC117 with the R2 edit';History='No conversation memory';Tools='Text only';Tip='Type /quit to exit and release the trial. Use Chat for a regular conversation.';File='work\qop26\trial26.py';Need='work\qop26\variants\r2\weights.q8'}
 [pscustomobject]@{Id='r3';Name='R3';Group='Lab';Short='Decision training';Title='Try a trained decision';Kind='STANDALONE TERMINAL';Blurb='Run the R3 student trained on complete decisions. Each prompt is independent. This is a direct text comparison.';Weights='SC117 with the R3 edit';History='No conversation memory';Tools='Text only';Tip='Type /quit to exit and release the trial. Use Chat for a regular conversation.';File='work\qop27\trial27.py';Need='work\qop27\variants\complete\weights.q8'}
 [pscustomobject]@{Id='r4';Name='R4';Group='Lab';Short='Evidence and recovery';Title='Try the R4 student';Kind='STANDALONE TERMINAL';Blurb='Compare the four-block edit on single prompts or synthetic tasks. The terminal prints the available exercises when it opens.';Weights='SC117 with the R4 edit';History='No conversation memory';Tools='Text and built-in trial exercises';Tip='Use /high for thinking or /direct for a quick answer. Type /quit to release the trial.';File='work\qop28\trial28.py';Need='work\qop28\variants\r4\weights.q8'}
)
function New-QnCommand($entry) {
    if (!$entry.File) {return $null}
    $file=Join-Path $Root $entry.File
    $need=Join-Path $Root $entry.Need
    $exe=$PsExe
    $argsLine='-NoLogo -NoProfile -NonInteractive -WindowStyle Hidden -File "'+$file+'"'
    if ($entry.Group -eq 'Lab') {
        $exe=$PyExe
        $argsLine='-B -X utf8 "'+$file+'"'
        if ($entry.Id -eq 'r1') {$argsLine+=' desktop'}
    }
    foreach ($f in @($file,$exe,$need,$PyExe,$AppExe)) {
        if (!(Test-Path -LiteralPath $f -PathType Leaf)) {return $null}
    }
    return [pscustomobject]@{Exe=$exe;Line=$argsLine;WorkingFolder=[IO.Path]::GetDirectoryName($file);Interactive=($entry.Group -eq 'Lab')}
}
function Get-QnActivity {
    $open=@(Get-Process -Name 'qwen-code-desktop' -ErrorAction SilentlyContinue)
    $workers=@(Get-CimInstance -ClassName Win32_Process -Filter "Name='python.exe' OR Name='powershell.exe' OR Name='pwsh.exe' OR Name='node.exe'" -Property ProcessId,ParentProcessId,Name,CommandLine)
    foreach ($job in $workers) {
        if ($job.Name -eq 'python.exe' -and $job.CommandLine -match '(?i)[\\/]trial(26|27|28)\.py["\s]*$') {
            $which=@{'26'='R2';'27'='R3';'28'='R4'}[$Matches[1]]
            return "$which terminal open"
        }
        if ($job.Name -eq 'python.exe' -and $job.CommandLine -match '(?i)[\\/]student\.py"?\s+desktop\s*$') {return 'R1 open'}
        if ($job.Name -match 'powershell|pwsh' -and $job.CommandLine -match '(?i)-File\s+"[^"]*[\\/](Start Local Qwen Desktop|Open Role Trial|Start Sampling Preview)\.ps1"') {return 'Qwen starting'}
    }
    if ($open.Count) {
        $pids=@($open | ForEach-Object {$_.Id})
        $nodes=@($workers | Where-Object {$_.Name -eq 'node.exe' -and $_.ParentProcessId -in $pids})
        if ($nodes | Where-Object {$_.CommandLine -match 'desktop-runtimes[\\/]sampler-'}) { return 'Sampling open' }
        $allnodes=$nodes+@($workers | Where-Object {$_.Name -eq 'node.exe' -and $_.ParentProcessId -in @($nodes.ProcessId)})
        foreach ($item in @(@('Qwen4-action-study\trial-profile\sessions','Role Trial open'),@('Qwen4-weight-transfer\desktop-profile\sessions','R1 open'),@('Qwen4-local\state\qwen-desktop-profile\sessions','Daily open'))) {
            $folder=Join-Path $Out $item[0]
            if (Test-Path -LiteralPath $folder) {
                foreach ($record in (Get-ChildItem -LiteralPath $folder -File -Filter '*.json' -ErrorAction SilentlyContinue)) {
                    if ($record.Name -match '^(\d+)-' -and [int]$Matches[1] -in @($allnodes.ProcessId)) {return $item[1]}
                }
            }
        }
        return 'Desktop open'
    }
    if (Test-Path -LiteralPath (Join-Path $Work 'qop30\busy.flag')) {return 'Comparison active'}
    return 'Ready'
}
function Get-QnLock {
    try {return Get-QnActivity} catch {return 'Status unavailable'}
}
function Get-QnGate($entry,$state) {
    if (!$entry.File) {return @('Pending','Only the installed modes can be launched. This one is still in development.',$false)}
    if (!(New-QnCommand $entry)) {return @('Unavailable','An installed file is missing. Use your normal shortcut.',$false)}
    if ($state -eq 'Status unavailable') {return @('Check status','Cannot confirm whether Qwen is open. Try again in a moment.',$false)}
    if ($state -ne 'Ready') {
        if ($state -eq ($entry.Name+' open') -or $state -eq ($entry.Name+' terminal open')) {return @('Already open','You are using this mode. Select another to compare its settings.',$false)}
        if ($state -match 'terminal open') {return @('In use','Finish the lab trial with /quit. This button will unlock automatically.',$false)}
        if ($state -in @('Comparison active','Qwen starting')) {return @('In use','Another Qwen session is starting or running. Wait for it to finish.',$false)}
        return @('Close Qwen first','Finish your chat and quit Qwen Desktop to switch. This button will unlock automatically.',$false)
    }
    if ($entry.Group -eq 'Lab') {return @(('Open '+$entry.Name),'Finish phone use first. Lab trials share the GPU.',$true)}
    return @(('Open '+$entry.Name),'Opens one session. Your regular shortcuts and defaults stay as they are.',$true)
}

Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase
[System.Windows.Media.RenderOptions]::ProcessRenderMode=[System.Windows.Interop.RenderMode]::SoftwareOnly
[xml]$markup=[IO.File]::ReadAllText((Join-Path $PSScriptRoot 'Chooser.xaml'))
$reader=New-Object System.Xml.XmlNodeReader($markup)
try {$win=[Windows.Markup.XamlReader]::Load($reader)}finally{$reader.Dispose()}
if (Test-Path -LiteralPath $AppExe) {
    try {Add-Type -AssemblyName System.Drawing
        $ico=[System.Drawing.Icon]::ExtractAssociatedIcon($AppExe)
        try {$win.Icon=[System.Windows.Interop.Imaging]::CreateBitmapSourceFromHIcon($ico.Handle,[Windows.Int32Rect]::Empty,[Windows.Media.Imaging.BitmapSizeOptions]::FromEmptyOptions())}finally{$ico.Dispose()}
    }catch{}
}
$ui=@{}
foreach($key in 'Layout','Items','ChatTab','LabTab','Go','Live','Dot','Tip','Status','Kind','Blurb','History','Title','Weights','Tools') {
    $ui[$key]=$win.FindName($key)
    if ($null -eq $ui[$key]) {throw "Missing control $key"}
}
$activity=Get-QnLock
$pending=$null
function Set-QnDisplay {
    $item=$ui.Items.SelectedItem
    if (!$item) {return}
    foreach ($key in 'Kind','Blurb','Title','History','Weights','Tools','Tip') {$ui[$key].Text=$item.$key}
    $info=Get-QnGate $item $script:activity
    $ui.Live.Text=$script:activity
    $ui.Dot.Fill=if ($script:activity -eq 'Ready') {'#80DBC9'}else{'#F6C178'}
    $ui.Go.Content=$info[0]
    $ui.Go.Foreground=if ($info[2]) {'#0B2522'} else {'#F4F8FF'}
    $ui.Status.Text=$info[1]
    $ui.Go.IsEnabled=[bool]$info[2] -and !$script:pending
}
function Set-QnGroup([string]$group) {
    $ui.ChatTab.Background=if ($group -eq 'Chat') {'#3B4D65'}else{'#202732'}
    $ui.LabTab.Background=if ($group -eq 'Lab') {'#3B4D65'}else{'#202732'}
    $ui.Items.ItemsSource=@($Library | Where-Object {$_.Group -eq $group})
    $index=0
    for ($j=0;$j -lt $ui.Items.Items.Count;$j++) {if ($script:activity.StartsWith($ui.Items.Items[$j].Name+' ')) {$index=$j}}
    $ui.Items.SelectedIndex=$index
    Set-QnDisplay
}
$ui.Items.Add_SelectionChanged({Set-QnDisplay})
$ui.ChatTab.Add_Click({Set-QnGroup 'Chat'})
$ui.LabTab.Add_Click({Set-QnGroup 'Lab'})
$win.Add_PreviewKeyDown({if ($_.Key -eq 'Escape') {$win.Close()}})
if ($activity -match '^R[1-4] ') {Set-QnGroup 'Lab'}else{Set-QnGroup 'Chat'}
# A dry run exits before the launch handler or periodic refresh can be registered.
if ($VerifyOnly -or $RenderSamples) {
    $was=$activity
    "Observed state = $was"
    foreach ($group in 'Chat','Lab') {
        Set-QnGroup $group
        for ($index=0;$index -lt $ui.Items.Items.Count;$index++) {
            $ui.Items.SelectedIndex=$index
            $item=$ui.Items.SelectedItem
            $plan=New-QnCommand $item
            foreach ($state in @('Ready','Sampling open','Status unavailable','Desktop open','Comparison active','R4 terminal open')) {
                $script:activity=$state
                Set-QnDisplay
                if ($ui.Go.IsEnabled -ne ($state -eq 'Ready' -and $item.Id -ne 'web' -and $null -ne $plan)) {throw "Wrong launch state for $($item.Id)"}
                if ($ui.Title.Text -ne $item.Title) {throw 'Stale detail view'}
                if ($state -in @('Ready','Sampling open')) {
                    $ui.Layout.Measure((New-Object Windows.Size(730,490)))
                    $ui.Layout.Arrange((New-Object Windows.Rect(0,0,730,490)))
                    $ui.Layout.UpdateLayout()
                    foreach ($label in 'Tip','Title','History','Tools','Status','Blurb') {
                        $box=$ui[$label]
                        if ($box.ActualWidth -lt 90 -or $box.ActualHeight -lt 12) {throw "Layout error in $label"}
                        $measured=$box.ActualHeight
                        $widthForCheck=$box.ActualWidth+$box.Margin.Left+$box.Margin.Right
                        $box.Measure((New-Object Windows.Size($widthForCheck,1000)))
                        if ($box.DesiredSize.Height -gt ($measured+$box.Margin.Top+$box.Margin.Bottom+3)) {throw "Truncated $label on $($item.Id) in $state"}
                    }
                    if ($RenderSamples -and (($state -eq 'Ready' -and $item.Id -in 'base','r4','web') -or ($state -eq 'Sampling open' -and $item.Id -eq 'sample'))) {
                        $ui.Layout.Measure((New-Object Windows.Size(730,490)))
                        $ui.Layout.Arrange((New-Object Windows.Rect(0,0,730,490)))
                        $ui.Layout.UpdateLayout()
                        $target=New-Object Windows.Media.Imaging.RenderTargetBitmap(730,490,96,96,[Windows.Media.PixelFormats]::Pbgra32)
                        $target.Render($ui.Layout)
                        $enc=New-Object Windows.Media.Imaging.PngBitmapEncoder
                        $enc.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($target))
                        $dest=[IO.File]::Create((Join-Path $PSScriptRoot ('test-'+$item.Id+'.png')))
                        try {$enc.Save($dest)}finally{$dest.Dispose()}
                    }
                }
            }
            "$($item.Id) | entry present = $($null -ne $plan)"
        }
    }
    'Selector UI and local paths checked. No application launched.'
    return
}
$locker=[Threading.Mutex]::new($false,'Local\QwenNemSessionPicker-v1')
$owned=$false
try {
    try {$owned=$locker.WaitOne(0)}catch [Threading.AbandonedMutexException] {$owned=$true}
    if (!$owned) {[void][Windows.MessageBox]::Show('The chooser is already open. Use Alt+Tab to return to it.','Choose Qwen');return}
    $timer=New-Object Windows.Threading.DispatcherTimer
    $timer.Interval=[TimeSpan]::FromSeconds(2)
    $timer.Add_Tick({
      if ($script:pending) {
          if (!$script:pending.HasExited) {return}
          if ($script:pending.ExitCode -eq 0) {$win.Close();return}
          $script:pending=$null
          $ui.Items.IsEnabled=$true
          $ui.ChatTab.IsEnabled=$true
          $ui.LabTab.IsEnabled=$true
          [void][Windows.MessageBox]::Show($win,'The installed launcher stopped. Check the original shortcut for details. No other mode will be launched.','Choose Qwen')
      }
      $actual=Get-QnLock
      if ($script:activity -ne $actual) {$script:activity=$actual;Set-QnDisplay}
    })
    $ui.Go.Add_Click({
        $entry=$ui.Items.SelectedItem
        if ($script:pending -or !$entry) {return}
        $script:activity=Get-QnLock
        Set-QnDisplay
        if (!$ui.Go.IsEnabled) {return}
        $plan=New-QnCommand $entry
        if (!$plan) {return}
        try {
            $ui.Go.IsEnabled=$false
            if ($plan.Interactive) {
                # The terminal is the intended interactive UI for these opt-in lab scripts.
                [void](Start-Process -FilePath $plan.Exe -ArgumentList $plan.Line -WorkingDirectory $plan.WorkingFolder -WindowStyle Normal -PassThru -ErrorAction Stop)
                $win.Close()
            } else {
                $script:pending=Start-Process -FilePath $plan.Exe -ArgumentList $plan.Line -WorkingDirectory $plan.WorkingFolder -WindowStyle Hidden -PassThru -ErrorAction Stop
                $ui.Go.Content='Starting...'
                $ui.Status.Text='Opening Qwen Desktop. A cold start can take a minute.'
                $ui.Live.Text='Starting '+$entry.Name
                $ui.Items.IsEnabled=$false
                $ui.ChatTab.IsEnabled=$false
                $ui.LabTab.IsEnabled=$false
            }
        } catch {
            [void][Windows.MessageBox]::Show($win,'The selected launcher could not be started. Use the original shortcut.','Choose Qwen')
            Set-QnDisplay
        }
    })
    $win.Add_Closed({$timer.Stop()})
    $timer.Start()
    [void]$win.ShowDialog()
}finally{
    if ($owned) {$locker.ReleaseMutex()}
    $locker.Dispose()
}
