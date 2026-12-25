# DermaOnco-AI PowerShell Launcher
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "DermaOnco-AI Application Launcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$projectPath = $PSScriptRoot
Set-Location $projectPath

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

# Check if best.pt exists
if (-not (Test-Path "best.pt")) {
    Write-Host "[WARNING] best.pt YOLO model not found!" -ForegroundColor Yellow
    Write-Host "Image analysis feature will not work." -ForegroundColor Yellow
    Write-Host "Please add your trained YOLO model file." -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "[INFO] Starting DermaOnco-AI..." -ForegroundColor Green
Write-Host "[INFO] Open the 'Running on' address shown below in your browser" -ForegroundColor Green
Write-Host ""
Write-Host "Press CTRL+C to stop the server" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Run the application
$python = Join-Path $projectPath ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) { $python = "python" }
& $python app.py

Read-Host "Press Enter to exit"

