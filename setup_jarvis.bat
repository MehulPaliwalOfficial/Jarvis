@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
  echo Python 3.11 or newer was not found. Install Python from python.org and enable the Python launcher.
  pause
  exit /b 1
)

py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"
if errorlevel 1 (
  echo Python 3.11 or newer is required. Install a supported version, then run setup again.
  pause
  exit /b 1
)

if exist ".venv\Scripts\python.exe" (
  echo Existing JARVIS environment found. Reusing it.
) else (
  py -3 -m venv .venv
  if errorlevel 1 (
    echo Could not create the virtual environment.
    pause
    exit /b 1
  )
)

".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
  echo Could not update pip. Check your internet connection and try again.
  pause
  exit /b 1
)

echo.
echo JARVIS setup complete. Start it with launch_jarvis.bat
echo Optional voice: .venv\Scripts\python.exe -m pip install -r requirements-voice.txt
pause
