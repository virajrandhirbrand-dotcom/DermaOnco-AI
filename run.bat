@echo off
echo ========================================
echo DermaOnco-AI Application Launcher
echo ========================================
echo.

REM Set Google Cloud credentials
set GOOGLE_APPLICATION_CREDENTIALS=%~dp0gen-lang-client-0204689202-80d5fc6624a6.json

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

REM Check if serviceaccountkey.json exists
if not exist "serviceaccountkey.json" (
    echo [WARNING] serviceaccountkey.json not found!
    echo Firebase authentication may not work.
    echo.
)

REM Check if best.pt exists
if not exist "best.pt" (
    echo [WARNING] best.pt YOLO model not found!
    echo Image analysis feature will not work.
    echo Please add your trained YOLO model file.
    echo.
)

echo [INFO] Starting DermaOnco-AI...
echo [INFO] Application will be available at: http://localhost:5000
echo.
echo Press CTRL+C to stop the server
echo ========================================
echo.

python app.py

pause

