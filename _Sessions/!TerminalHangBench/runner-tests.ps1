# Runner contract tests for run-supervised.ps1 (AGENTTERMINAL-IP01 TC-01..TC-10). ASCII-only output: one PASS/FAIL line per test.
# Usage: pwsh -NoProfile -NonInteractive -File runner-tests.ps1 [-Runner <path>] [-ProcessKit <path>]
param(
  [string]$Runner = (Join-Path $PSScriptRoot '..\..\PromptSystemV4.7\skills\terminal-robustness\run-supervised.ps1'),
  [string]$ProcessKit = (Join-Path $PSScriptRoot '_download_gitignore\venv\Scripts\processkit.exe')
)
$ErrorActionPreference = 'Stop'
$Runner = (Resolve-Path -LiteralPath $Runner).Path
$pwshExe = (Get-Process -Id $PID).Path
$work = Join-Path $PSScriptRoot '_agentwork\.tmp_runner tests'
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
$null = New-Item -ItemType Directory -Path $work
$utf8Strict = [System.Text.UTF8Encoding]::new($false, $true)
$results = @()

function Invoke-Runner([string]$ScriptPath, [int]$Expected, [string]$Supervisor, [int]$Alive = 0) {
  $runnerArgs = @('-NoProfile', '-NonInteractive', '-File', $Runner, '-Script', $ScriptPath, '-Expected', "$Expected")
  if ($Supervisor) { $runnerArgs += @('-ProcessKit', $Supervisor) }
  if ($Alive -gt 0) { $runnerArgs += @('-AliveSeconds', "$Alive") }
  $null = & $pwshExe @runnerArgs
  $retVal = @{ Exit = $LASTEXITCODE; Base = ($ScriptPath -replace '\.(ps1|py)$', '') }
  $retVal.Log = if (Test-Path -LiteralPath "$($retVal.Base)_log.txt") { Get-Content -LiteralPath "$($retVal.Base)_log.txt" -Raw } else { '' }
  return $retVal
}
function Add-Result([string]$Id, [bool]$Pass, [string]$Detail) {
  $script:results += $Pass
  $state = if ($Pass) { 'PASS' } else { 'FAIL' }
  Write-Output ("{0} {1} {2}" -f $state, $Id, ($Detail -replace '[^\x20-\x7E]', '?' -replace '\s+', ' '))
}
function New-TestScript([string]$Name, [string]$Content) {
  $path = Join-Path $work $Name
  [System.IO.File]::WriteAllText($path, $Content, [System.Text.UTF8Encoding]::new($true))
  return $path
}

# TC-01 PowerShell, 3 lines, exit 0 (folder name with space = TC-08)
$run = Invoke-Runner (New-TestScript 'tc01.ps1' "1..3 | ForEach-Object { Write-Output `"line `$_`" }") 30 $ProcessKit
$lines = (Get-Content -LiteralPath "$($run.Base)_out.txt").Count
Add-Result 'TC-01+TC-08' (($run.Exit -eq 0) -and ($run.Log -match 'DONE exit=0') -and ($lines -eq 3)) "exit=$($run.Exit) lines=$lines"

# TC-02 Python output is live before exit
$pyScript = New-TestScript 'tc02.py' "import time`nfor i in range(1, 5):`n    print(f'line {i}')`n    time.sleep(1)`n"
$job = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$pyScript`"", '-Expected', '30', '-ProcessKit', "`"$ProcessKit`"") -WindowStyle Hidden -PassThru
Start-Sleep -Seconds 3
$liveBase = $pyScript -replace '\.py$', ''
$liveText = ''
if (Test-Path -LiteralPath "${liveBase}_out.txt") {
  $stream = [System.IO.File]::Open("${liveBase}_out.txt", 'Open', 'Read', 'ReadWrite, Delete')
  $reader = [System.IO.StreamReader]::new($stream); $liveText = $reader.ReadToEnd(); $reader.Dispose()
}
$liveLines = ([regex]::Matches($liveText, 'line \d')).Count
$stillRunning = -not $job.HasExited
$null = $job.WaitForExit(30000)
Add-Result 'TC-02' (($liveLines -ge 1) -and $stillRunning) "lines@3s=$liveLines running=$stillRunning"

# TC-03 missing script -> ERROR, exit 2
$run = Invoke-Runner (Join-Path $work 'missing.ps1') 30 $ProcessKit
Add-Result 'TC-03' (($run.Exit -eq 2) -and ($run.Log -match 'ERROR reason=script-not-found') -and ($run.Log -notmatch 'START')) "exit=$($run.Exit) log=$($run.Log)"

# TC-04 no Python reachable -> ERROR interpreter-not-found (runner copy without .tools, PATH reduced)
$isolated = Join-Path $work 'a\b\c\d'
$null = New-Item -ItemType Directory -Path $isolated -Force
Copy-Item -LiteralPath $Runner -Destination $isolated
$savedPath = $env:PATH
$env:PATH = "$env:SystemRoot\System32;$(Split-Path -Parent $pwshExe)"
$savedRunner = $Runner; $Runner = Join-Path $isolated 'run-supervised.ps1'
$run = Invoke-Runner (New-TestScript 'tc04.py' "print('x')`n") 30 $ProcessKit
$Runner = $savedRunner; $env:PATH = $savedPath
Add-Result 'TC-04' (($run.Exit -eq 2) -and ($run.Log -match 'ERROR reason=interpreter-not-found')) "exit=$($run.Exit) log=$($run.Log)"

# TC-05 non-ASCII output decodes as strict UTF-8 (PowerShell and Python)
foreach ($case in @(@{ Name = 'tc05.ps1'; Body = "Write-Output 'Gr$([char]0xFC)$([char]0xDF)e $([char]0x2013) test'" }, @{ Name = 'tc05.py'; Body = "print('Gr\u00fc\u00dfe \u2013 test')`n" })) {
  $run = Invoke-Runner (New-TestScript $case.Name $case.Body) 30 $ProcessKit
  $decoded = ''; $ok = $true
  try { $decoded = $utf8Strict.GetString([System.IO.File]::ReadAllBytes("$($run.Base)_out.txt")) } catch { $ok = $false }
  $ok = $ok -and $decoded.Contains("Gr$([char]0xFC)$([char]0xDF)e")
  Add-Result "TC-05 $($case.Name)" $ok "exit=$($run.Exit) utf8=$ok"
}

# TC-06 exit code propagation
$run = Invoke-Runner (New-TestScript 'tc06.ps1' "Write-Output 'x'; exit 3") 30 $ProcessKit
Add-Result 'TC-06 ps1' (($run.Exit -eq 3) -and ($run.Log -match 'DONE exit=3')) "exit=$($run.Exit)"
$run = Invoke-Runner (New-TestScript 'tc06.py' "import sys`nsys.exit(3)`n") 30 $ProcessKit
Add-Result 'TC-06 py' (($run.Exit -eq 3) -and ($run.Log -match 'DONE exit=3')) "exit=$($run.Exit)"

# TC-07 stop file -> tree killed, KILLED exit=124 with the reason from the file
$stopScript = New-TestScript 'tc07.ps1' "Start-Sleep -Seconds 120"
$job = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$stopScript`"", '-Expected', '5', '-ProcessKit', "`"$ProcessKit`"") -WindowStyle Hidden -PassThru
$null = $job.Handle
Start-Sleep -Seconds 4
$stopBase = $stopScript -replace '\.ps1$', ''
Set-Content -LiteralPath "${stopBase}_stop.txt" -Value 'hang: no progress'
$ended = $job.WaitForExit(20000)
$stopLog = Get-Content -LiteralPath "${stopBase}_log.txt" -Raw
Add-Result 'TC-07' ($ended -and ($job.ExitCode -eq 124) -and ($stopLog -match 'KILLED exit=124 .*reason=hang: no progress')) "ended=$ended exit=$($job.ExitCode)"

# TC-09 no deadline: 7 s of work with expected 2 s finishes; ALIVE lines carry elapsed, cpu, out, err, procs
$run = Invoke-Runner (New-TestScript 'tc09.ps1' "1..7 | ForEach-Object { Start-Sleep -Seconds 1; Write-Output `"line `$_`" }") 2 $ProcessKit 2
$aliveLines = ([regex]::Matches($run.Log, 'ALIVE elapsed=\d+s cpu=[\d.]+s out=\d+ err=\d+ procs=\d+')).Count
Add-Result 'TC-09' (($run.Exit -eq 0) -and ($run.Log -match 'DONE exit=0 .*expected=2s') -and ($aliveLines -ge 2)) "exit=$($run.Exit) alive=$aliveLines"

# TC-10 a script that exits with its own code 124 is DONE, not KILLED
$run = Invoke-Runner (New-TestScript 'tc10.ps1' "exit 124") 30 $ProcessKit
Add-Result 'TC-10' (($run.Exit -eq 124) -and ($run.Log -match 'DONE exit=124') -and ($run.Log -notmatch 'KILLED')) "exit=$($run.Exit)"

# TC-11 kill script: line while running; runner cancelled -> next runner logs LEFTOVER; kill script ends the survivors; file deleted after a normal end
$killScript = Join-Path $work '.tmp_kill.ps1'
$cancelScript = New-TestScript 'tc11.ps1' "& '$pwshExe' -NoProfile -NonInteractive -Command 'Start-Sleep -Seconds 120'"
$job = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$cancelScript`"", '-Expected', '5', '-ProcessKit', "`"$ProcessKit`"") -WindowStyle Hidden -PassThru
$null = $job.Handle
Start-Sleep -Seconds 6
$killLine = if (Test-Path -LiteralPath $killScript) { @(Get-Content -LiteralPath $killScript | Where-Object { $_ -match 'script=tc11\.ps1$' })[0] } else { '' }
$treePids = @(); if ($killLine -match '^Get-Process -Id ([\d,]+) ') { $treePids = [int[]]($Matches[1] -split ',') }
$job.Kill(); $null = $job.WaitForExit(5000); Start-Sleep -Seconds 1
$aliveBefore = @(Get-Process -Id $treePids -ErrorAction SilentlyContinue).Count
$run = Invoke-Runner (New-TestScript 'tc11b.ps1' "Write-Output 'x'") 5 $ProcessKit
$leftoverLogged = $run.Log -match 'LEFTOVER script=tc11\.ps1 pids=[\d,]+ kill=\.tmp_kill\.ps1'
if (Test-Path -LiteralPath $killScript) { $null = & $pwshExe -NoProfile -NonInteractive -File $killScript }
Start-Sleep -Seconds 1
$aliveAfter = @(Get-Process -Id $treePids -ErrorAction SilentlyContinue).Count
$run = Invoke-Runner (New-TestScript 'tc11c.ps1' "Write-Output 'x'") 5 $ProcessKit
$fileGone = -not (Test-Path -LiteralPath $killScript)
Add-Result 'TC-11' (($treePids.Count -ge 2) -and ($aliveAfter -eq 0) -and $fileGone -and (($aliveBefore -eq 0) -or $leftoverLogged)) "pids=$($treePids.Count) aliveBefore=$aliveBefore leftover=$leftoverLogged aliveAfter=$aliveAfter fileGone=$fileGone"

# TC-12 -Topic: own kill script per topic in one folder; a runner of another topic still reports the leftover; files deleted when empty
$topicScript = New-TestScript 'tc12.ps1' "Start-Sleep -Seconds 120"
$job = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$topicScript`"", '-Expected', '5', '-Topic', 'P01-Demo', '-ProcessKit', "`"$ProcessKit`"") -WindowStyle Hidden -PassThru
$null = $job.Handle
Start-Sleep -Seconds 5
$topicFile = Join-Path $work '.tmp_kill_P01-Demo.ps1'
$topicFileExists = Test-Path -LiteralPath $topicFile
$defaultFileExists = Test-Path -LiteralPath $killScript
$job.Kill(); $null = $job.WaitForExit(5000); Start-Sleep -Seconds 1
$otherArgs = @('-NoProfile', '-NonInteractive', '-File', $Runner, '-Script', (New-TestScript 'tc12b.ps1' "Write-Output 'x'"), '-Expected', '5', '-Topic', 'P02-Other', '-ProcessKit', $ProcessKit)
$null = & $pwshExe @otherArgs
$otherLog = Get-Content -LiteralPath (Join-Path $work 'tc12b_log.txt') -Raw
$leftoverLogged = $otherLog -match 'LEFTOVER script=tc12\.ps1 pids=[\d,]+ kill=\.tmp_kill_P01-Demo\.ps1'
if ($topicFileExists) { $null = & $pwshExe -NoProfile -NonInteractive -File $topicFile }
Start-Sleep -Seconds 1
$null = & $pwshExe @otherArgs
$filesGone = @(Get-ChildItem -LiteralPath $work -Filter '.tmp_kill*.ps1' -File).Count -eq 0
Add-Result 'TC-12' ($topicFileExists -and (-not $defaultFileExists) -and $leftoverLogged -and $filesGone) "topicFile=$topicFileExists defaultFile=$defaultFileExists leftover=$leftoverLogged filesGone=$filesGone"

# Fallback mode (no processkit): WARN line and normal result
$run = Invoke-Runner (New-TestScript 'tcfb.ps1' "Write-Output 'x'") 30 (Join-Path $work 'no-processkit.exe')
Add-Result 'TC-FB' (($run.Exit -eq 0) -and ($run.Log -match 'WARN processkit not found') -and ($run.Log -match 'DONE exit=0')) "exit=$($run.Exit)"

# WFREASONING-TP01 Category 1: new runner features (-LogFolder, trailing script arguments, START line, OVERRUN, contract-line echo)
function Invoke-RunnerCapture([string[]]$RunnerArgs) {
  $stdout = & $pwshExe @(@('-NoProfile', '-NonInteractive', '-File', $Runner) + $RunnerArgs) 2>$null
  return @{ Exit = $LASTEXITCODE; Lines = @($stdout) }
}

# WF-TC-02: old call form stdout -> first line START, last line the end line; no echo for a child without contract lines
$noContractScript = New-TestScript 'wftc02.ps1' "Write-Output 'plain output, no contract lines'"
$run = Invoke-RunnerCapture @('-Script', $noContractScript, '-Expected', '10', '-ProcessKit', $ProcessKit)
$firstOk = $run.Lines.Count -ge 1 -and $run.Lines[0] -match "^START: log='.*', stop='.*'$"
$lastOk = $run.Lines[-1] -match '^DONE exit=0'
$noEcho = ($run.Lines.Count -eq 2)
Add-Result 'WF-TC-02' ($firstOk -and $lastOk -and $noEcho) "first=$($run.Lines[0]) last=$($run.Lines[-1]) count=$($run.Lines.Count)"

# WF-TC-03: .py child with script arguments --name "a b", q"x, it's, C:\trail\ -> child prints each argument unchanged
$pyArgScript = New-TestScript 'wftc03.py' "import sys`nprint('ARGV:' + '|'.join(sys.argv[1:]))"
$run = Invoke-RunnerCapture @('-Script', $pyArgScript, '-Expected', '10', '-ProcessKit', $ProcessKit, '--name', 'a b', 'q"x', "it's", 'C:\trail\')
$outText = Get-Content -LiteralPath ($pyArgScript -replace '\.py$', '_out.txt') -Raw
Add-Result 'WF-TC-03' ($run.Exit -eq 0 -and $outText -match [regex]::Escape('ARGV:--name|a b|q"x|it''s|C:\trail\')) "exit=$($run.Exit) out=$outText"

# WF-TC-04: .ps1 child with scan -Scope "C:\a b" -List it's -> child receives Scope and List bound by name
$ps1ArgScript = New-TestScript 'wftc04.ps1' "param([string]`$Scope = '', [string]`$List = '')`nWrite-Output `"SCAN:`$Scope|`$List`""
$run = Invoke-RunnerCapture @('-Script', $ps1ArgScript, '-Expected', '10', '-ProcessKit', $ProcessKit, '-Scope', 'C:\a b', '-List', "it's")
$outText = Get-Content -LiteralPath ($ps1ArgScript -replace '\.ps1$', '_out.txt') -Raw
Add-Result 'WF-TC-04' ($run.Exit -eq 0 -and $outText -match [regex]::Escape("SCAN:C:\a b|it's")) "exit=$($run.Exit) out=$outText"

# WF-TC-06: -LogFolder to a missing folder -> folder created, log/out/err/kill files there, none beside the script
$logFolder = Join-Path $work 'wftc06-logs'
if (Test-Path -LiteralPath $logFolder) { Remove-Item -LiteralPath $logFolder -Recurse -Force }
$lfScript = New-TestScript 'wftc06.ps1' "Write-Output 'x'"
$run = Invoke-RunnerCapture @('-Script', $lfScript, '-Expected', '10', '-ProcessKit', $ProcessKit, '-LogFolder', $logFolder)
$folderCreated = Test-Path -LiteralPath $logFolder
$filesInFolder = @(Get-ChildItem -LiteralPath $logFolder -Filter '*_log.txt' -ErrorAction SilentlyContinue).Count -ge 1
$noFilesBesideScript = -not (Test-Path -LiteralPath ($lfScript -replace '\.ps1$', '_log.txt'))
Add-Result 'WF-TC-06' ($run.Exit -eq 0 -and $folderCreated -and $filesInFolder -and $noFilesBesideScript) "folder=$folderCreated inFolder=$filesInFolder besideScript=$(-not $noFilesBesideScript)"

# WF-TC-07: 2 parallel calls of one script in the same second with one -LogFolder -> distinct names with suffix b
$parFolder = Join-Path $work 'wftc07-logs'
if (Test-Path -LiteralPath $parFolder) { Remove-Item -LiteralPath $parFolder -Recurse -Force }
$null = New-Item -ItemType Directory -Path $parFolder -Force
$parScript = New-TestScript 'wftc07.ps1' "Start-Sleep -Milliseconds 300; Write-Output 'x'"
$job1 = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$parScript`"", '-Expected', '10', '-ProcessKit', "`"$ProcessKit`"", '-LogFolder', "`"$parFolder`"") -WindowStyle Hidden -PassThru
Start-Sleep -Milliseconds 50
$job2 = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$parScript`"", '-Expected', '10', '-ProcessKit', "`"$ProcessKit`"", '-LogFolder', "`"$parFolder`"") -WindowStyle Hidden -PassThru
$null = $job1.WaitForExit(15000); $null = $job2.WaitForExit(15000)
$logNames = @(Get-ChildItem -LiteralPath $parFolder -Filter '*_log.txt' | ForEach-Object { $_.Name })
Add-Result 'WF-TC-07' ($logNames.Count -eq 2) "logs=$($logNames -join ',')"

# WF-TC-08: child prints MODE, 2 GUARD, DATA, RESULT plus free text and a malformed GUARD line -> only the 5 contract lines echoed, in order
$contractScript = New-TestScript 'wftc08.ps1' @"
Write-Output 'free text line'
Write-Output 'MODE: scan (reason=test)'
Write-Output 'GUARD: first OK.'
Write-Output 'GUARD without colon'
Write-Output 'GUARD: second FAIL: reason=x'
Write-Output 'DATA: counts items=3'
Write-Output 'RESULT: PASSED'
"@
$run = Invoke-RunnerCapture @('-Script', $contractScript, '-Expected', '10', '-ProcessKit', $ProcessKit)
$echoLines = @($run.Lines | Select-Object -Skip 2)
$expected = @('MODE: scan (reason=test)', 'GUARD: first OK.', 'GUARD: second FAIL: reason=x', 'DATA: counts items=3', 'RESULT: PASSED')
$orderOk = ($echoLines.Count -eq $expected.Count)
if ($orderOk) { for ($i = 0; $i -lt $expected.Count; $i++) { if ($echoLines[$i] -ne $expected[$i]) { $orderOk = $false } } }
Add-Result 'WF-TC-08' $orderOk "echo=$($echoLines -join ' / ')"

# WF-TC-09: child prints 250 GUARD lines -> 200 echoed, then a truncation warning naming 250
$manyScript = New-TestScript 'wftc09.ps1' "1..250 | ForEach-Object { Write-Output `"GUARD: item`$_ OK.`" }"
$run = Invoke-RunnerCapture @('-Script', $manyScript, '-Expected', '10', '-ProcessKit', $ProcessKit)
$echoLines = @($run.Lines | Select-Object -Skip 2)
$guardCount = @($echoLines | Where-Object { $_ -match '^GUARD: item\d+ OK\.$' }).Count
$warnLine = @($echoLines | Where-Object { $_ -match '^WARNING: Echo truncated -> 200 of 250 contract lines shown' })[0]
Add-Result 'WF-TC-09' ($guardCount -eq 200 -and $warnLine) "guardCount=$guardCount warn=$warnLine"

# WF-TC-10: -Expected 1, child sleeps 35s -> end line carries OVERRUN
$overrunScript = New-TestScript 'wftc10.ps1' "Start-Sleep -Seconds 35; Write-Output 'x'"
$run = Invoke-RunnerCapture @('-Script', $overrunScript, '-Expected', '1', '-ProcessKit', $ProcessKit)
Add-Result 'WF-TC-10' ($run.Exit -eq 0 -and $run.Lines[1] -match 'DONE exit=0.*OVERRUN$') "end=$($run.Lines[1])"

# WF-TC-11: -Expected 20, child sleeps 45s (above 2x, below 3x) -> no OVERRUN
$noOverrunScript = New-TestScript 'wftc11.ps1' "Start-Sleep -Seconds 45; Write-Output 'x'"
$run = Invoke-RunnerCapture @('-Script', $noOverrunScript, '-Expected', '20', '-ProcessKit', $ProcessKit)
Add-Result 'WF-TC-11' ($run.Exit -eq 0 -and $run.Lines[1] -notmatch 'OVERRUN') "end=$($run.Lines[1])"

# WF-TC-12: -Expected 0, child sleeps 5s -> no OVERRUN
$zeroExpectedScript = New-TestScript 'wftc12.ps1' "Start-Sleep -Seconds 5; Write-Output 'x'"
$run = Invoke-RunnerCapture @('-Script', $zeroExpectedScript, '-Expected', '0', '-ProcessKit', $ProcessKit)
Add-Result 'WF-TC-12' ($run.Exit -eq 0 -and $run.Lines[1] -notmatch 'OVERRUN') "end=$($run.Lines[1])"

# WF-TC-13: stop file named in the START line created during a run -> KILLED exit=124, echo of lines printed so far
$stopEchoScript = New-TestScript 'wftc13.ps1' "Write-Output 'GUARD: before OK.'; Start-Sleep -Seconds 120"
$job = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$stopEchoScript`"", '-Expected', '5', '-ProcessKit', "`"$ProcessKit`"") -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $work 'wftc13_runner_stdout.txt')
Start-Sleep -Seconds 2
$stopPath = ($stopEchoScript -replace '\.ps1$', '_stop.txt')
Set-Content -LiteralPath $stopPath -Value 'hang: WF-TC-13'
$ended = $job.WaitForExit(20000)
$runnerStdout = Get-Content -LiteralPath (Join-Path $work 'wftc13_runner_stdout.txt') -Raw -ErrorAction SilentlyContinue
Add-Result 'WF-TC-13' ($ended -and ($job.ExitCode -eq 124) -and $runnerStdout -match 'KILLED exit=124' -and $runnerStdout -match 'GUARD: before OK\.') "ended=$ended exit=$($job.ExitCode) stdout=$runnerStdout"

# WF-TC-14: cancelled runner with -LogFolder -> kill script lives in the log folder; next start in that folder logs LEFTOVER while the tree still lives
$lfLeftoverFolder = Join-Path $work 'wftc14-logs'
if (Test-Path -LiteralPath $lfLeftoverFolder) { Remove-Item -LiteralPath $lfLeftoverFolder -Recurse -Force }
$leftoverScript = New-TestScript 'wftc14.ps1' "& '$pwshExe' -NoProfile -NonInteractive -Command 'Start-Sleep -Seconds 120'"
$job = Start-Process -FilePath $pwshExe -ArgumentList @('-NoProfile', '-NonInteractive', '-File', "`"$Runner`"", '-Script', "`"$leftoverScript`"", '-Expected', '5', '-ProcessKit', "`"$ProcessKit`"", '-LogFolder', "`"$lfLeftoverFolder`"") -WindowStyle Hidden -PassThru
$null = $job.Handle
Start-Sleep -Seconds 4
$killScriptPath = Join-Path $lfLeftoverFolder '.tmp_kill.ps1'
$killLine = if (Test-Path -LiteralPath $killScriptPath) { @(Get-Content -LiteralPath $killScriptPath | Where-Object { $_ -match 'script=wftc14\.ps1$' })[0] } else { '' }
$treePids = @(); if ($killLine -match '^Get-Process -Id ([\d,]+) ') { $treePids = [int[]]($Matches[1] -split ',') }
$job.Kill(); $null = $job.WaitForExit(5000); Start-Sleep -Seconds 1
$aliveBefore = @(Get-Process -Id $treePids -ErrorAction SilentlyContinue).Count
$run2Script = New-TestScript 'wftc14b.ps1' "Write-Output 'x'"
$null = Invoke-RunnerCapture @('-Script', $run2Script, '-Expected', '5', '-ProcessKit', $ProcessKit, '-LogFolder', $lfLeftoverFolder)
$run2LogFile = @(Get-ChildItem -LiteralPath $lfLeftoverFolder -Filter '.tmp_wftc14b_*_log.txt' | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
$run2Log = if ($run2LogFile) { Get-Content -LiteralPath $run2LogFile -Raw } else { '' }
$leftoverLogged = $run2Log -match 'LEFTOVER script=wftc14\.ps1'
if (Test-Path -LiteralPath $killScriptPath) { $null = & $pwshExe -NoProfile -NonInteractive -File $killScriptPath }
Start-Sleep -Seconds 1
$aliveAfter = @(Get-Process -Id $treePids -ErrorAction SilentlyContinue).Count
Add-Result 'WF-TC-14' (($treePids.Count -ge 1) -and (($aliveBefore -eq 0) -or $leftoverLogged) -and ($aliveAfter -eq 0)) "pids=$($treePids.Count) aliveBefore=$aliveBefore leftover=$leftoverLogged aliveAfter=$aliveAfter"

# WF-TC-15: child exits 1 with RESULT: FAILED -> end line DONE exit=1, runner exit code 1
$failScript = New-TestScript 'wftc15.ps1' "Write-Output 'RESULT: FAILED (guards_failed=1)'; exit 1"
$run = Invoke-RunnerCapture @('-Script', $failScript, '-Expected', '10', '-ProcessKit', $ProcessKit)
Add-Result 'WF-TC-15' ($run.Exit -eq 1 -and $run.Lines[1] -match 'DONE exit=1') "exit=$($run.Exit) end=$($run.Lines[1])"

$passed = @($results | Where-Object { $_ }).Count
Write-Output "SUMMARY $passed/$($results.Count) passed"
Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
