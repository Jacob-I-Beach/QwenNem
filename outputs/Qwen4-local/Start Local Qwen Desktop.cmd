@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Start Local Qwen Desktop.ps1"
if errorlevel 1 pause
