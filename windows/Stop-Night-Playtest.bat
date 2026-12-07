@echo off
rem Stops a running night playtest: the testers log out, then the report is written.
cd /d "%~dp0.."
python tools\nightrun\night.py stop
echo The night playtest will stop within a minute.
timeout /t 5 >nul
