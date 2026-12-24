@echo off
cd /d "%~dp0"
set PY=py -3
%PY% --version >nul 2>nul || set PY=python
%PY% --version >nul 2>nul || (
  echo Python is needed. Get it from https://www.python.org/downloads/ and run this again.
  echo In the installer, tick "Add python.exe to PATH".
  pause
  exit /b 1
)
%PY% -m pip install --quiet -r requirements.txt
%PY% patch.py install %1
pause
