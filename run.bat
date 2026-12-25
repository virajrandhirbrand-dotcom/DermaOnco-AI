@echo off
echo ========================================
echo DermaOnco-AI Application Launcher
echo ========================================
echo.

cd /d "%~dp0"

REM Check if .env file exists
if not exist ".env" (
    echo [ERROR] .env file not found!
    echo Please create a .env file with your GEMINI_API_KEY
    echo.
    echo Example:
    echo GEMINI_API_KEY=your_api_key_here
    echo YOLO_MODEL_PATH=best.pt
    echo.
    pause
    exit /b 1
)

REM Check if best.pt exists
if not exist "best.pt" (
    echo [WARNING] best.pt YOLO model not found!
    echo Image analysis feature will not work.
    echo Please add your trained YOLO model file.
    echo.
)

echo [INFO] Starting DermaOnco-AI...
echo [INFO] Open the "Running on" address shown below in your browser
echo.
echo Press CTRL+C to stop the server
echo ========================================
echo.

set PYTHON=python
if exist ".venv\Scripts\python.exe" set PYTHON=.venv\Scripts\python.exe
"%PYTHON%" app.py

pause

