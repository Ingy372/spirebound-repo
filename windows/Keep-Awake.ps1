# Keeps this PC awake while the Spirebound server runs (roadmap BT6), so friends are not cut off when Windows would
# otherwise go to sleep. Started by Start-Spirebound.ps1 and Restart-Server.ps1 in a hidden window; one copy at a time.
#
# How it works: once a minute it checks the game port. While the server answers, it asks Windows to stay awake (the
# screen may still turn off; the PC does not sleep). When the server has been down for 10 minutes in a row (longer than
# a restart takes), it lets go and closes itself, and Windows goes back to its normal sleep settings.
# Stop-Spirebound.bat closes it at once. Also writes .local\server_status.json (up or down, and when it last checked).
#
#   powershell -File windows\Keep-Awake.ps1                 the live server (game port 7172)
#   powershell -File windows\Keep-Awake.ps1 -Port 7472      a test copy (BT6's own check)
param([int]$Port = 7172, [int]$DownMinutes = 10, [int]$Every = 60, [string]$Status = "")

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
if (-not $Status) { $Status = Join-Path $Root ".local\server_status.json" }
$Log = Join-Path $Root ".local\keep_awake.log"

# one copy per port
$mutex = New-Object System.Threading.Mutex($false, "Global\SpireboundKeepAwake$Port")
if (-not $mutex.WaitOne(0)) { exit 0 }

Add-Type -Namespace Spire -Name Power -MemberDefinition @"
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
"@
$ES_CONTINUOUS = [uint32]"0x80000000"
$ES_SYSTEM_REQUIRED = [uint32]"0x00000001"

function Note($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') [port $Port] $m" | Add-Content -Path $Log -Encoding utf8 }
function PortOpen($p) {
    try { $c = New-Object Net.Sockets.TcpClient; $r = $c.BeginConnect("127.0.0.1", $p, $null, $null)
          $ok = $r.AsyncWaitHandle.WaitOne(1500) -and $c.Connected; $c.Close(); return $ok } catch { return $false }
}
function WriteStatus($up) {
    $o = @{ up = [bool]$up; port = $Port; checked = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ") }
    try { ($o | ConvertTo-Json -Compress) | Set-Content -Path $Status -Encoding utf8 } catch { }
}

Note "started (pid $PID): keeping the PC awake while the server answers"
$downSince = $null
$holding = $false
try {
    while ($true) {
        $up = PortOpen $Port
        WriteStatus $up
        if ($up) {
            $downSince = $null
            # (repeated every minute: the request lasts while this window lives)
            [void][Spire.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED)
            if (-not $holding) { Note "server up: holding the PC awake"; $holding = $true }
        } else {
            if (-not $downSince) { $downSince = Get-Date; Note "server not answering" }
            if (((Get-Date) - $downSince).TotalMinutes -ge $DownMinutes) { Note "server down for $DownMinutes minutes: letting go"; break }
        }
        Start-Sleep -Seconds $Every
    }
} finally {
    [void][Spire.Power]::SetThreadExecutionState($ES_CONTINUOUS)   # back to Windows' own settings
    WriteStatus (PortOpen $Port)
    Note "stopped: the PC sleeps as usual again"
    $mutex.ReleaseMutex()
}
