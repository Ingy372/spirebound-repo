@echo off
rem Saves and stops the Spirebound server (in WSL) and closes the client.
taskkill /IM otclient.exe >nul 2>&1
rem only the live server in /root/sb (its game server, website, Arbiter and night watch): the night server and every
rem session's test copy keep running (tools/stop_server_wsl.sh finds the live copy's processes by their folder)
wsl -d Ubuntu -u root -- bash -c "tr -d '\r' < /mnt/c/Users/Muth3/Desktop/spirebound-repo/tools/stop_server_wsl.sh | bash -s /root/sb 7172"
rem BT6: the PC may sleep again (closes the keep-awake helper of the live server; test copies' helpers have -Port)
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.CommandLine -like '*Keep-Awake.ps1*' -and $_.CommandLine -notlike '*-Port*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo Spirebound stopped. (The server saves the world as it shuts down.)
timeout /t 3 >nul
