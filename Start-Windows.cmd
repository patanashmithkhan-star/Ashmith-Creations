@echo off
setlocal
cd /d "%~dp0"
title Ashmith Creations - Local website
if not exist ".venv\Scripts\python.exe" (
  echo Preparing the local Python environment...
  py -3.12 -m venv .venv
  if errorlevel 1 goto :python_error
)
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.lock
if errorlevel 1 goto :failed
".venv\Scripts\python.exe" -m app.local
if errorlevel 1 goto :failed
exit /b 0

:python_error
echo Install Python 3.12 with the Python launcher, then run this file again.
:failed
echo See README.md for manual startup and troubleshooting.
pause
exit /b 1
