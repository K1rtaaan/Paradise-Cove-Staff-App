# ============================================================
# Paradise Cove Staff Dinner App - Environment Setup (PowerShell)
# Run this script from the project folder in Windows PowerShell
# ============================================================

$ErrorActionPreference = "Stop"

Write-Host "🌴 Paradise Cove Staff Dinner App - Setup" -ForegroundColor Cyan
Write-Host ""

# 1. Create virtual environment
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create venv. Make sure Python is installed and 'python' works in your terminal." -ForegroundColor Red
        Write-Host "Try running 'python --version' first." -ForegroundColor Red
        exit 1
    }
    Write-Host "✓ Virtual environment created." -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists." -ForegroundColor Green
}

# 2. Activate the environment for this session
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# 3. Upgrade pip (good practice)
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# 4. Install requirements
Write-Host "Installing dependencies from requirements.txt..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host ""
Write-Host "✅ Environment setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To run the app in the future, use these commands:" -ForegroundColor Cyan
Write-Host "    .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "    streamlit run app.py" -ForegroundColor White
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Add your logo.jpg (optional but recommended)"
Write-Host "  2. Complete the Google Sheets + credentials setup (see README.md)"
Write-Host "  3. Replace the placeholder SPREADSHEET_ID in app.py or use .streamlit/secrets.toml"
Write-Host ""
