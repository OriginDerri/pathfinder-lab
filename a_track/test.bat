@echo off
setlocal
cd /d "%~dp0"

python astar_visualizer.py --self-test
if errorlevel 1 (
    echo.
    echo Self-test failed.
    pause
    exit /b 1
)

pause
