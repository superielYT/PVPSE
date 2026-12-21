@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3.11+ is required for this developer preview.
  echo Install Python from python.org and run this again.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 goto :fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :fail
".venv\Scripts\python.exe" launcher.py
if errorlevel 1 goto :fail
exit /b 0
:fail
echo PVPSE Launcher setup failed. Review the message above.
pause
exit /b 1
