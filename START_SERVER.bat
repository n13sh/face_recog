@echo off
title TACTICAL HUD SYSTEMS v1.0
color 0a
echo ========================================
echo       TACTICAL HUD SYSTEMS v1.0
echo ========================================
echo [STATUS] ENGAGING OPTICAL SENSORS...
echo [STATUS] INITIALIZING YOLOv8 ENGINE...
echo.

cd /d "%~dp0"

:: Activate virtual environment if it exists
if exist "..\.venv\Scripts\activate.bat" (
    echo [STATUS] ACTIVATING TACTICAL ENV...
    call "..\.venv\Scripts\activate.bat"
) else if exist ".venv\Scripts\activate.bat" (
    echo [STATUS] ACTIVATING TACTICAL ENV...
    call ".venv\Scripts\activate.bat"
)

:: DEBUG: Verify environment
echo [DEBUG] PYTHON PATH:
where python
echo.

echo [LINK] HUD FEED: http://localhost:5000
echo [LINK] INTEL DASHBOARD: http://localhost:5000/admin
echo.
echo [COMMAND] PRESS CTRL+C TO DISENGAGE
echo ========================================
echo.

python backend\app.py

pause
