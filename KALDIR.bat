@echo off
chcp 65001 >nul
title Vampire Bloodlines - Turkce Dublaji Kaldir
if "%~1"=="" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kur.ps1" -Kaldir
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kur.ps1" -Kaldir -Oyun "%~1"
)
echo.
pause
