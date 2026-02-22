# CAP Theorem Simulator - Quick Start Script (PowerShell/Windows)
# This script sets up and runs the simulator in one command
# Run with: powershell -ExecutionPolicy Bypass -File quickstart.ps1

$ErrorActionPreference = "Stop"

# Colors
$Success = "Green"
$Warning = "Yellow"
$Error = "Red"

Write-Host "" 
Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor $Success
Write-Host "║  CAP Theorem Simulator - Quick Start Setup             ║" -ForegroundColor $Success
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor $Success

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host "`n[1/5] Checking Python installation..." -ForegroundColor $Warning
try {
    $PythonVersion = python --version 2>&1
    Write-Host "✓ $PythonVersion found" -ForegroundColor $Success
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

Write-Host "`n[2/5] Creating Python virtual environment..." -ForegroundColor $Warning
if (-not (Test-Path "venv")) {
    python -m venv venv | Out-Null
    Write-Host "✓ Virtual environment created" -ForegroundColor $Success
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor $Success
}

Write-Host "`n[3/5] Activating virtual environment..." -ForegroundColor $Warning
& ".\venv\Scripts\Activate.ps1"
Write-Host "✓ Virtual environment activated" -ForegroundColor $Success

Write-Host "`n[4/5] Installing dependencies..." -ForegroundColor $Warning
python -m pip install --upgrade pip | Out-Null
pip install -r requirements.txt | Out-Null
Write-Host "✓ Dependencies installed" -ForegroundColor $Success

Write-Host "`n[5/5] Running CAP Theorem Simulator..." -ForegroundColor $Warning
Write-Host "`n════════════════════════════════════════════════════════" -ForegroundColor $Success
Write-Host ""

python simulator.py

Write-Host ""
Write-Host "════════════════════════════════════════════════════════" -ForegroundColor $Success
Write-Host "✓ Simulation completed successfully!" -ForegroundColor $Success
Write-Host "`nNext steps:" -ForegroundColor $Success
Write-Host "  • Run tests:        powershell -ExecutionPolicy Bypass -File run-tests.ps1"
Write-Host "  • Run specific test: python test_scenarios.py"
Write-Host "  • Read docs:        Get-Content README.md"
