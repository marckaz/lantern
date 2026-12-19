@echo off
rem Lantern launcher for Windows. Double-click to start.
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3 is required. Install it from python.org, ticking "Add python.exe to PATH".
  pause
  exit /b 1
)
if not exist modules\*.lkm python build_module.py --all
python server.py %*
pause
