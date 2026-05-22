@echo off
setlocal
cd /d "%~dp0"

python --version >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Please install Python 3.10 or newer.
    pause
    exit /b 1
)

python astar_visualizer.py
if errorlevel 1 (
    echo.
    echo The program exited with an error.
    pause
    exit /b 1
)

