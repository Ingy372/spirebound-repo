# PL13: has Windows take Spirebound's backups on a schedule, with no restart needed:
#   "Spirebound hourly backup"   every hour (skipped by itself when the live server is not running; newest 24 kept)
#   "Spirebound nightly backup"  every night at 04:00 (newest 30 kept); a missed one runs when the PC is next on
# Both run windows\Backup-Spirebound.ps1 hidden, as you, only while you are signed in (no password is stored).
#   powershell -File windows\Install-Backup-Schedule.ps1                         install (or update) both
#   powershell -File windows\Install-Backup-Schedule.ps1 -CopyTo "D:\Spirebound backups"   also copy every backup there
#   powershell -File windows\Install-Backup-Schedule.ps1 -Show                   what is installed, and the last runs
#   powershell -File windows\Install-Backup-Schedule.ps1 -Remove                 take both away again
#   -Prefix "Spirebound TEST" names the tasks differently (for a test install that is removed afterwards)
param([string]$CopyTo = "", [switch]$Show, [switch]$Remove, [string]$Prefix = "Spirebound", [string]$NightlyAt = "04:00")
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Script = Join-Path $PSScriptRoot "Backup-Spirebound.ps1"
$names = @{ hourly = "$Prefix hourly backup"; nightly = "$Prefix nightly backup" }

if ($Remove) {
    foreach ($n in $names.Values) {
        if (Get-ScheduledTask -TaskName $n -ErrorAction SilentlyContinue) { Unregister-ScheduledTask -TaskName $n -Confirm:$false; Write-Host "Removed: $n" }
    }
    return
}
if ($Show) {
    foreach ($n in $names.Values) {
        $t = Get-ScheduledTask -TaskName $n -ErrorAction SilentlyContinue
        if (-not $t) { Write-Host "$n : not installed"; continue }
        $i = $t | Get-ScheduledTaskInfo
        Write-Host ("{0} : {1}; last run {2} (result {3}); next {4}" -f $n, $t.State, $i.LastRunTime, $i.LastTaskResult, $i.NextRunTime)
    }
    $cfg = Join-Path $Root ".local\backup_copy_to.txt"
    Write-Host ("Copy off this disk: " + $(if (Test-Path $cfg) { (Get-Content $cfg -TotalCount 1) } else { "not set" }))
    return
}
if ($CopyTo) {
    New-Item -ItemType Directory -Force -Path (Join-Path $Root ".local") | Out-Null
    Set-Content -Path (Join-Path $Root ".local\backup_copy_to.txt") -Value $CopyTo -Encoding ascii
    Write-Host "Every backup will also be copied to $CopyTo"
}
function Action($kind) {
    New-ScheduledTaskAction -Execute "powershell.exe" -WorkingDirectory $Root `
        -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$Script`" -Kind $kind"
}
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 20) -MultipleInstances IgnoreNew
$me = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$hourly = New-ScheduledTaskTrigger -Once -At ((Get-Date).Date.AddHours((Get-Date).Hour + 1)) -RepetitionInterval (New-TimeSpan -Hours 1)
$nightly = New-ScheduledTaskTrigger -Daily -At $NightlyAt
Register-ScheduledTask -TaskName $names.hourly -Action (Action "hourly") -Trigger $hourly -Settings $settings -Principal $me `
    -Description "Spirebound: a database backup every hour while the server runs (PL13)" -Force | Out-Null
Register-ScheduledTask -TaskName $names.nightly -Action (Action "nightly") -Trigger $nightly -Settings $settings -Principal $me `
    -Description "Spirebound: the nightly database backup, kept 30 nights (PL13)" -Force | Out-Null
Write-Host "Installed: $($names.hourly) (every hour) and $($names.nightly) (every night at $NightlyAt)."
Write-Host "Backups go to $(Join-Path $Root 'backups'); the log is .local\backup.log."
