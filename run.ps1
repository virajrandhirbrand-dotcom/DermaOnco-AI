# DermaOnco-AI PowerShell Launcher
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "DermaOnco-AI Application Launcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Set Google Cloud credentials
$projectPath = $PSScriptRoot
$env:GOOGLE_APPLICATION_CREDENTIALS = Join-Path $projectPath "gen-lang-client-0204689202-80d5fc6624a6.json"

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "[ERROR] .env file not found!" -ForegroundColor Red
    Write-Host "Please create a .env file with your GEMINI_API_KEY" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Example:" -ForegroundColor Yellow
    Write-Host "GEMINI_API_KEY=your_api_key_here" -ForegroundColor Gray
    Write-Host "YOLO_MODEL_PATH=best.pt" -ForegroundColor Gray
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if serviceaccountkey.json exists
if (-not (Test-Path "serviceaccountkey.json")) {
    Write-Host "[WARNING] serviceaccountkey.json not found!" -ForegroundColor Yellow
    Write-Host "Firebase authentication may not work." -ForegroundColor Yellow
    Write-Host ""
}

# Check if best.pt exists
if (-not (Test-Path "best.pt")) {
    Write-Host "[WARNING] best.pt YOLO model not found!" -ForegroundColor Yellow
    Write-Host "Image analysis feature will not work." -ForegroundColor Yellow
    Write-Host "Please add your trained YOLO model file." -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "[INFO] Google Cloud credentials set" -ForegroundColor Green
Write-Host "[INFO] Starting DermaOnco-AI..." -ForegroundColor Green
Write-Host "[INFO] Application will be available at: http://localhost:5000" -ForegroundColor Green
Write-Host ""
Write-Host "Press CTRL+C to stop the server" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Run the application
python app.py

Read-Host "Press Enter to exit"

