# Lets players on your Tailscale network (friends, a Grok Bot) reach the Spirebound server on this PC (roadmap 9.1).
# Must run as administrator (Open-Friend-Access.bat asks). It does three things, all only for this PC's Tailscale
# address, so nothing is opened to the rest of the internet:
#   1. forwards the game's ports (8080 website and login, 7172 game, 8090 client download) from the Tailscale address
#      to the server (the client logs in through 8080, so the old login port 7171 is not needed);
#   2. allows those ports through Windows Firewall, on the Tailscale address only;
#   3. adds a task, "Spirebound friend access", that does 1 again after every restart of the PC. Without it, friend
#      access stops working after a restart: Windows' forwarding service starts before Tailscale has its address,
#      cannot listen on it, and never tries again (found 2026-12-22: the rules were there, nothing was listening).
# Undo with Close-Friend-Access.bat (it removes the task too).
#   -AtStartup   what the task runs: waits up to 10 minutes for Tailscale, then 1 and the check, no window
#   -Show        no administrator needed: is it working now, is the task there, and when did it last run (from the log
#                .local\friend_access.log, which every run writes)
param([switch]$AtStartup, [switch]$Show)
$ErrorActionPreference = "Stop"
$ts = "C:\Program Files\Tailscale\tailscale.exe"
$ports = 8080, 7172, 8090
$log = Join-Path $PSScriptRoot "..\.local\friend_access.log"
function Say($text, $colour = "Gray") {
    $how = $(if ($AtStartup) { "[after a restart]" } else { "[by hand]" })
    try { New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null; Add-Content -Path $log -Value "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $how $text" } catch {}
    if (-not $AtStartup) { Write-Host $text -ForegroundColor $colour }
}
function Close-Window { if (-not $AtStartup) { Read-Host "Press Enter to close" } }

if ($Show) {
    $ErrorActionPreference = "Continue"
    $ip = (& $ts ip -4 2>$null | Select-Object -First 1)
    if ($ip) { $ip = $ip.Trim(); Write-Host "Tailscale: connected, this PC is $ip" } else { Write-Host "Tailscale: NOT connected on this PC" -ForegroundColor Red }
    $up = @()
    if ($ip) { $up = @(Get-NetTCPConnection -State Listen -LocalAddress $ip -ErrorAction SilentlyContinue | Where-Object { $_.LocalPort -in $ports } | ForEach-Object { $_.LocalPort } | Sort-Object -Unique) }
    $colour = $(if ($up.Count -ge $ports.Count) { "Green" } else { "Red" })
    Write-Host "Ports open to friends: $($up.Count) of $($ports.Count) ($(if ($up) { $up -join ', ' } else { 'none' }))" -ForegroundColor $colour
    $fw = Get-NetFirewallRule -DisplayName "Spirebound over Tailscale" -ErrorAction SilentlyContinue
    Write-Host "Firewall rule: $(if ($fw -and $fw.Enabled -eq 'True') { 'on' } elseif ($fw) { 'there but switched off' } else { 'missing' })"
    # a task made for the system account cannot be read without administrator rights, but Windows says
    # "Access is denied" for one that exists and "cannot find" for one that does not
    $q = (cmd /c 'schtasks /query /tn "Spirebound friend access" 2>&1') -join " "
    $task = $(if ($q -match "Spirebound friend access") { "there" } elseif ($q -match "denied") { "there" } elseif ($q -match "cannot find") { "MISSING (run Open-Friend-Access.bat once)" } else { "unknown: $q" })
    Write-Host "Restart task: $task"
    $boot = (Get-CimInstance Win32_OperatingSystem).LastBootUpTime
    $lines = @(Get-Content $log -ErrorAction SilentlyContinue)
    $after = @($lines | Where-Object { $_ -match "\[after a restart\]" })
    if ($after) { Write-Host "Last run after a restart: $($after[-1])" } else { Write-Host "Last run after a restart: none in the log yet" }
    if ($lines) { Write-Host "Last run of any kind:     $($lines[-1])" }
    Write-Host "This PC last started:     $($boot.ToString('yyyy-MM-dd HH:mm:ss'))"
    if ($after -and [datetime]::ParseExact($after[-1].Substring(0, 19), 'yyyy-MM-dd HH:mm:ss', $null) -lt $boot) {
        Write-Host "The task has not written to the log since this PC last started." -ForegroundColor Yellow
    }
    exit $(if ($up.Count -ge $ports.Count) { 0 } else { 1 })
}

$ip = $null
for ($i = 0; $i -lt ($(if ($AtStartup) { 120 } else { 1 })); $i++) {
    $ip = (& $ts ip -4 2>$null | Select-Object -First 1)
    if ($ip -and $ip -match '^100\.') { break }
    $ip = $null; Start-Sleep -Seconds 5
}
if (-not $ip) {
    Say "Tailscale is not connected on this PC. Open Tailscale from the Start menu, sign in, then run this again." "Red"
    Close-Window; exit 1
}
$ip = $ip.Trim()

# 1. the forwards: old ones for these ports (another Tailscale address, or ones the service never opened) go first
foreach ($p in $ports) {
    netsh interface portproxy show v4tov4 | Select-String "^\s*(\S+)\s+$p\s" | ForEach-Object {
        netsh interface portproxy delete v4tov4 listenaddress=$($_.Matches[0].Groups[1].Value) listenport=$p | Out-Null
    }
    netsh interface portproxy add v4tov4 listenaddress=$ip listenport=$p connectaddress=127.0.0.1 connectport=$p | Out-Null
}
function Listening { @(Get-NetTCPConnection -State Listen -LocalAddress $ip -ErrorAction SilentlyContinue | Where-Object { $_.LocalPort -in $ports }).Count }
Start-Sleep -Seconds 2
if ((Listening) -lt $ports.Count) {
    # the forwarding service (IP Helper) only opens forwards for addresses it saw when it started
    Restart-Service iphlpsvc -Force
    Start-Sleep -Seconds 3
}
$n = Listening

if (-not $AtStartup) {
    # 2. the firewall, Tailscale address only
    Get-NetFirewallRule -DisplayName "Spirebound over Tailscale" -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    New-NetFirewallRule -DisplayName "Spirebound over Tailscale" -Direction Inbound -Protocol TCP -LocalPort $ports -LocalAddress 100.64.0.0/10 -Action Allow | Out-Null
    # 3. the task that does 1 again after every restart
    $act = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$PSCommandPath`" -AtStartup"
    $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
    $who = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
    Register-ScheduledTask -TaskName "Spirebound friend access" -Action $act -Trigger (New-ScheduledTaskTrigger -AtStartup) -Settings $set -Principal $who -Force | Out-Null
    Say "the restart task is set up; the firewall rule is on"
}
if ($n -ge $ports.Count) {
    Say "Done. Players on your Tailscale network can reach the server at $ip (ports $($ports -join ', ')). This comes back by itself after a restart." "Green"
    Close-Window; exit 0
}
Say "The forwards are set but only $n of $($ports.Count) ports are listening on $ip. Restart the PC, or run this again." "Red"
Close-Window; exit 1
