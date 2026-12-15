@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Qwen4.ps1" -Action Open
if errorlevel 1 pause
