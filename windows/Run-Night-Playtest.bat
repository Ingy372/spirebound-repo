@echo off
rem First, for up to an hour and a half, five testers play every Floor 1 quest and system one by one (Jay, 2026-12-28).
rem Then the night playtest, two tests at once on their own test copy of the server (Jay, 2026-12-28): four testers roam freely,
rem and a fifth follows written directions (docs\playtests\GUIDED_TEST.md). If the PC is short of memory they take turns:
rem the guided test one night, the roaming one the next.
rem No AI and no cost while they play. The report lands in docs\playtests\night\, docs\playtests\guided\ and PLAYTEST_AUTO.md.
rem It does not start while your own game client is open, and stops if you open it. Stop it any time with
rem Stop-Night-Playtest.bat. Usually started by Windows every night at 23:00 (Install-Night-Playtest.bat).
cd /d "%~dp0.."
python tools\nightrun\night.py nightly --hours 7.9 --stop-at 06:50 %* >> .local\nightrun\nightly.log 2>&1
