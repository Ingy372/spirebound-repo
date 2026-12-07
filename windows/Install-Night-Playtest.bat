@echo off
rem Asks Windows to run the night playtest every third night at 23:00 (until 07:00). Run once. To undo it:
rem Install-Night-Playtest.bat remove
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-Night-Playtest.ps1" %*
pause
