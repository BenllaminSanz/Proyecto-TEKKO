@echo off
cd /d "%~dp0"
set "PY_EXE=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
if exist "%PY_EXE%" (
    "%PY_EXE%" slacker-u.py --backend windows --scale 0
) else (
    where py >nul 2>&1
    if not errorlevel 1 (
        py -3 slacker-u.py --backend windows --scale 0
    ) else (
        python slacker-u.py --backend windows --scale 0
    )
)
if errorlevel 1 pause
