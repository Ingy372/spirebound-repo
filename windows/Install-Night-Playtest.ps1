# Registers the night playtest with Windows' own scheduler (design 10, Q136): every night at 23:00 (two tests at once, Jay 2026-12-28), running
# windows\Run-Night-Playtest.bat. The run itself stops at 06:50, never starts while Jay's own game client is open and
# stops if he opens it. "remove" takes the task away again.
param([string]$Action = "install", [string]$At = "23:00", [int]$EveryDays = 1)
$name = "Spirebound Night Playtest"
if ($Action -eq "remove") {
    Unregister-ScheduledTask -TaskName $name -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "The night playtest is no longer scheduled."
    exit 0
}
$bat = Join-Path $PSScriptRoot "Run-Night-Playtest.bat"
$repo = Split-Path $PSScriptRoot -Parent
$act = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$bat`"" -WorkingDirectory $repo
if ($Action -eq "once") {   # a test: one run a few minutes from now
    $trig = New-ScheduledTaskTrigger -Once -At ([DateTime]::Parse($At))
} else {
    $trig = New-ScheduledTaskTrigger -Daily -DaysInterval $EveryDays -At ([DateTime]::Parse($At))
}
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable:$false -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Hours 8 -Minutes 30) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $name -Action $act -Trigger $trig -Settings $set -Force | Out-Null
$t = Get-ScheduledTask -TaskName $name
Write-Host "Scheduled: '$name' - next run $((Get-ScheduledTaskInfo -TaskName $name).NextRunTime)."
