@echo off
chcp 65001 > nul
title Cai dat Windows Task Scheduler (Tin tuc 2h + Gia 2 phien + Chay bu 23:00)

set SCRIPT_DIR=%~dp0
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%05_setup_windows_scheduler.ps1" -Install -NoPause
echo.
pause
