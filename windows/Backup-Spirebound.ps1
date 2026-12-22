# Saves a copy of the Spirebound database (characters, houses, guilds, market, world progress)
# into the "backups" folder next to the repo. The database lives inside WSL (Ubuntu), so this asks WSL to do the work
# (tools/db_wsl.sh). Run it any time with Backup-Spirebound.bat. Start-Spirebound.bat also runs it before each start.
#   -Kind hourly    PL13: taken every hour by Windows' scheduler, only while the live server runs (newest 24 kept)
#   -Kind nightly   PL13: taken every night (newest 30 kept); the start/restart backups keep their newest 14
# Copy off this disk (PL13): when .local\backup_copy_to.txt names a folder (a second disk, e.g. D:\Spirebound backups),
# every new backup is copied there too, keeping the same number of each kind. A missing disk only writes a warning into
# .local\backup.log; the backup itself still counts.
param([ValidateSet("", "hourly", "nightly")][string]$Kind = "")
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Log = Join-Path $Root ".local\backup.log"
function Note($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') [$(if ($Kind) { $Kind } else { 'start' })] $m" | Add-Content -Path $Log -Encoding utf8; Write-Host $m }
$wslRoot = "/mnt/" + $Root.Substring(0,1).ToLower() + $Root.Substring(2).Replace("\", "/")
$t0 = Get-Date
$out = & wsl.exe -d Ubuntu -u root -- bash -c "tr -d '\r' < '$wslRoot/tools/db_wsl.sh' | bash -s backup '$wslRoot' $Kind" 2>&1
$out | ForEach-Object { Write-Host $_ }
if ($LASTEXITCODE -ne 0) { Note "FAILED: $($out -join ' ')"; throw "The backup did not work (see the message above)." }
$Backups = Join-Path $Root "backups"
$prefix = if ($Kind) { "spirebound_${Kind}_" } else { "spirebound_2" }
$new = Get-ChildItem -Path $Backups -Filter "$prefix*.sql.zip" -ErrorAction SilentlyContinue |
    Where-Object { $_.LastWriteTime -ge $t0.AddSeconds(-5) } | Sort-Object LastWriteTime | Select-Object -Last 1
if (-not $new) { Note "nothing new ($($out -join ' '))"; return }
Note "saved $($new.Name) ($([int]($new.Length / 1KB)) KB)"
$cfg = Join-Path $Root ".local\backup_copy_to.txt"
if (-not (Test-Path $cfg)) { return }
$dest = (Get-Content $cfg -TotalCount 1).Trim()
if (-not $dest) { return }
try {
    if (-not (Test-Path (Split-Path -Qualifier $dest) )) { throw "the disk $(Split-Path -Qualifier $dest) is not connected" }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Path $new.FullName -Destination $dest -Force
    $keep = switch ($Kind) { "hourly" { 24 } "nightly" { 30 } default { 14 } }
    Get-ChildItem -Path $dest -Filter "$prefix*.sql.zip" | Sort-Object LastWriteTime -Descending | Select-Object -Skip $keep |
        Remove-Item -Force
    Note "copied to $dest"
} catch {
    Note "WARNING: not copied off this disk: $($_.Exception.Message)"
}
