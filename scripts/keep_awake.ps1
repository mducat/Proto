<#
.SYNOPSIS
  Keeps the PC from sleeping during long runs, without changing power settings.

.DESCRIPTION
  Uses SetThreadExecutionState: Windows will not go to sleep while this script runs. Nothing is
  written to the power plan, so there is nothing to restore: when the script stops (end of the
  watched runs, Ctrl+C, window closed, -Stop), normal sleep comes back by itself.

  Modes:
    (default)        stay awake while any python process runs; exit when none is left
    -Id 1234,5678    stay awake while these processes run
    -Name foo,bar    stay awake while processes with these names run (instead of python)
    -Forever         stay awake until Ctrl+C or -Stop
    -Background      relaunch itself in a hidden window and return at once (same options)
    -Stop            stop a background instance
    -Status          show whether a background instance runs, and the plan's sleep timeouts
    -SleepAfter N    (changes the power plan) sleep after N idle minutes on mains; 0 = never.
                     Use it to undo the old powercfg commands, which set it to never.

.EXAMPLE
  .\scripts\keep_awake.ps1 -Background            # awake until the last python run ends
  .\scripts\keep_awake.ps1 -Background -Forever   # awake until .\scripts\keep_awake.ps1 -Stop
  .\scripts\keep_awake.ps1 -Id 12345              # awake while process 12345 runs
  .\scripts\keep_awake.ps1 -SleepAfter 30         # give back normal sleep after 30 min
#>
param(
    [int[]]$Id,
    [string[]]$Name = @('python', 'pythonw'),
    [switch]$Forever,
    [switch]$Display,
    [switch]$Background,
    [switch]$Stop,
    [switch]$Status,
    [int]$SleepAfter = -1,
    [int]$PollSeconds = 30
)

$ErrorActionPreference = 'Stop'
$pidFile = Join-Path $env:TEMP 'proto_keep_awake.pid'

function Get-Instance {
    if (-not (Test-Path $pidFile)) { return $null }
    $p = Get-Process -Id ([int](Get-Content $pidFile)) -ErrorAction SilentlyContinue
    if ($p -and $p.ProcessName -match 'powershell|pwsh') { return $p }
    Remove-Item $pidFile -ErrorAction SilentlyContinue
    return $null
}

if ($Stop) {
    $p = Get-Instance
    if ($p) { Stop-Process -Id $p.Id; Remove-Item $pidFile -ErrorAction SilentlyContinue; "Stopped keep-awake (pid $($p.Id))." }
    else { 'No keep-awake instance running.' }
    return
}

if ($SleepAfter -ge 0) {
    powercfg /change standby-timeout-ac $SleepAfter
    powercfg /change hibernate-timeout-ac $SleepAfter
    if ($SleepAfter -eq 0) { 'Sleep on mains: never (power plan changed).' }
    else { "Sleep on mains: after $SleepAfter min idle (power plan changed)." }
    return
}

if ($Status) {
    $p = Get-Instance
    if ($p) { "Keep-awake running (pid $($p.Id))." } else { 'No keep-awake instance running.' }
    $q = powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE
    $ac = ($q | Select-String '0x[0-9a-fA-F]{8}' | Select-Object -Last 2 | Select-Object -First 1).Matches[0].Value
    $min = [Convert]::ToInt32($ac, 16) / 60
    if ($min -eq 0) { 'Power plan, sleep on mains: never.' } else { "Power plan, sleep on mains: after $min min idle." }
    'Requests that currently block sleep (powercfg /requests, needs admin) can explain a PC that stays awake.'
    return
}

if ($Background) {
    if (Get-Instance) { 'A keep-awake instance already runs; -Stop it first.'; return }
    $args2 = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"", '-PollSeconds', $PollSeconds)
    if ($Forever) { $args2 += '-Forever' }
    if ($Display) { $args2 += '-Display' }
    if ($Id) { $args2 += @('-Id', ($Id -join ',')) }
    elseif ($PSBoundParameters.ContainsKey('Name')) { $args2 += @('-Name', ($Name -join ',')) }
    $p = Start-Process powershell -ArgumentList $args2 -WindowStyle Hidden -PassThru
    "Keep-awake started in the background (pid $($p.Id)). Stop with: .\scripts\keep_awake.ps1 -Stop"
    return
}

Add-Type -Namespace Proto -Name Power -MemberDefinition @'
[DllImport("kernel32.dll")]
public static extern uint SetThreadExecutionState(uint esFlags);
'@
$ES_CONTINUOUS = [uint32]'0x80000000'
$ES_SYSTEM_REQUIRED = [uint32]'0x00000001'
$ES_DISPLAY_REQUIRED = [uint32]'0x00000002'
$flags = $ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED
if ($Display) { $flags = $flags -bor $ES_DISPLAY_REQUIRED }

function Test-Watched {
    if ($Forever) { return $true }
    if ($Id) { return [bool](Get-Process -Id $Id -ErrorAction SilentlyContinue) }
    return [bool](Get-Process -Name $Name -ErrorAction SilentlyContinue)
}

$PID | Set-Content $pidFile
try {
    [void][Proto.Power]::SetThreadExecutionState($flags)
    $what = if ($Forever) { 'until stopped' } elseif ($Id) { "while pid $($Id -join ', ') runs" } else { "while $($Name -join '/') runs" }
    "$(Get-Date -Format HH:mm) Keeping the PC awake $what. Ctrl+C to stop."
    while (Test-Watched) { Start-Sleep -Seconds $PollSeconds }
    "$(Get-Date -Format HH:mm) Nothing left to watch; sleep allowed again."
}
finally {
    [void][Proto.Power]::SetThreadExecutionState($ES_CONTINUOUS)
    if ((Test-Path $pidFile) -and ((Get-Content $pidFile) -eq "$PID")) { Remove-Item $pidFile -ErrorAction SilentlyContinue }
}
