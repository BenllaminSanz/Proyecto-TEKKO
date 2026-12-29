@echo off
title Slacker U - Sincronizar personajes y muebles al juego
cd /d "%~dp0modular_v1"
set "PY_EXE=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
if exist "%PY_EXE%" (
    "%PY_EXE%" export_to_game.py --source cli --force-validation
) else (
    where py >nul 2>&1
    if not errorlevel 1 (
        py -3 export_to_game.py --source cli --force-validation
    ) else (
        python export_to_game.py --source cli --force-validation
    )
)
if errorlevel 1 pause
