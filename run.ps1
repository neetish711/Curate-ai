# CurateAI Launcher Script (PowerShell)

Write-Host ""
Write-Host "========================================"
Write-Host "  CurateAI - AI Shopping Assistant"
Write-Host "========================================"
Write-Host ""

# Navigate to script directory
Set-Location $PSScriptRoot

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "[*] Creating virtual environment..."
    & "C:\Program Files\Python311\python.exe" -m venv venv
}

# Activate virtual environment
Write-Host "[*] Activating virtual environment..."
& .\venv\Scripts\Activate.ps1

# Install/verify dependencies
Write-Host "[*] Installing/verifying dependencies..."
python -m pip install -q -r requirements.txt

# Run the app
Write-Host ""
Write-Host "[✓] Starting CurateAI..."
Write-Host ""
Write-Host "🚀 App will open at http://localhost:8501"
Write-Host ""

streamlit run app.py
