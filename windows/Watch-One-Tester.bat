@echo off
rem Watch one self-playing tester play Floor 1 in a window you can see, at normal speed, for half an hour.
rem   Watch-One-Tester.bat            the Ranger
rem   Watch-One-Tester.bat mystic     or vanguard, arcanist, mystic
rem It is set to level 20 first (on its own test server, never your game), buys its supplies, then hunts on its own.
rem Close your own game client first: the testers do not start while it is open. Stop it any time with
rem Stop-Night-Playtest.bat; the report then lands in docs\playtests\night\ (the newest file).
cd /d "%~dp0.."
set CLASS=%1
if "%CLASS%"=="" set CLASS=ranger
python tools\nightrun\night.py run --classes %CLASS% --from-level 20 --hours 0.5 --no-precheck --watch
pause
