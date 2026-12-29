@echo off
title Slacker U - Estudio Unificado de Pixel Art y Salas
cd /d "%~dp0modular_v1"
set "PY_EXE=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
if exist "%PY_EXE%" (
    "%PY_EXE%" iniciar_editor.py
) else (
    where py >nul 2>&1
    if not errorlevel 1 (
        py -3 iniciar_editor.py
    ) else (
        python iniciar_editor.py
    )
)
if errorlevel 1 pause
