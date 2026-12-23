@echo off
rem Says whether friends on Tailscale can reach the server right now, and whether it comes back after a restart (no administrator needed).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Open-Friend-Access.ps1" -Show
pause
