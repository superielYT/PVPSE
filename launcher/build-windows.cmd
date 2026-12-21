@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 goto :fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt pyinstaller==6.16.0
if errorlevel 1 goto :fail
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --name PVPSE-Launcher --collect-all minecraft_launcher_lib --copy-metadata minecraft-launcher-lib --add-data "logo.png;." launcher.py
if errorlevel 1 goto :fail
echo Executable: dist\PVPSE-Launcher.exe
pause
exit /b 0
:fail
echo Build failed. Review the message above.
pause
exit /b 1
