@echo off
rem The night playtest: four self-playing testers (one per class) play Floor 1 on their own test copy of the server.
rem No AI and no cost while they play. The report lands in docs\playtests\night\ and PLAYTEST_AUTO.md.
rem It does not start while your own game client is open, and stops if you open it. Stop it any time with
rem Stop-Night-Playtest.bat. Usually started by Windows every third night at 23:00 (Install-Night-Playtest.bat).
cd /d "%~dp0.."
python tools\nightrun\night.py run --hours 7.9 --stop-at 07:00 %*
