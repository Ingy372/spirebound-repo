@echo off
rem Asks Windows to run the night playtest every night at 23:00 (until 06:50). Run once. To undo it:
rem Install-Night-Playtest.bat remove
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-Night-Playtest.ps1" %*
pause
