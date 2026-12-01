@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo JARVIS environment not found. Run setup_jarvis.bat first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" run_jarvis.py %*
if errorlevel 1 pause
