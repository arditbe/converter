@echo off
REM MP4 -> MP3 converter launcher for Windows.
REM  - Double-click to pick files in a window.
REM  - Or drag and drop MP4 files / folders onto this file.

setlocal
cd /d "%~dp0"

REM Prefer the "py" launcher (installed with Python from python.org).
where py >nul 2>nul && (set "PY=py") || (set "PY=python")

%PY% --version >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install it from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during setup.
    pause
    exit /b 1
)

REM Install the dependency on first run.
%PY% -c "import imageio_ffmpeg" >nul 2>nul
if errorlevel 1 (
    echo Installing requirements, this only happens once...
    %PY% -m pip install -r requirements.txt
)

%PY% mp4_to_mp3.py %*

REM With no arguments the script pauses on its own; with dropped files, pause here.
if not "%~1"=="" pause
