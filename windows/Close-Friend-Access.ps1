# Undoes Open-Friend-Access: removes the port forwards, the firewall rule and the task that puts them back after a restart. Run as administrator.
foreach ($p in 8080, 7172, 8090) {
    netsh interface portproxy show v4tov4 | Select-String "\s$p\s" | ForEach-Object {
        $addr = ($_.Line -split '\s+')[0]
        netsh interface portproxy delete v4tov4 listenaddress=$addr listenport=$p | Out-Null
    }
}
Get-NetFirewallRule -DisplayName "Spirebound over Tailscale" -ErrorAction SilentlyContinue | Remove-NetFirewallRule
Unregister-ScheduledTask -TaskName "Spirebound friend access" -Confirm:$false -ErrorAction SilentlyContinue
Write-Host "Friend access closed." -ForegroundColor Green
Read-Host "Press Enter to close"
