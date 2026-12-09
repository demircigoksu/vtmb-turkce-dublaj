@echo off
chcp 65001 >nul
title Vampire Bloodlines - Turkce Dublaj Kurulumu
if "%~1"=="" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kur.ps1"
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kur.ps1" -Oyun "%~1"
)
echo.
pause
