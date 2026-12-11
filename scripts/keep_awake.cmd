@echo off
rem Keeps the PC awake (see keep_awake.ps1). Runs the script past the execution policy, changing no setting.
rem No argument (double-click): -Background, awake while any python process runs.
if "%~1"=="" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0keep_awake.ps1" -Background
  timeout /t 5 >nul
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0keep_awake.ps1" %*
)
