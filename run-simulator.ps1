# CAP Theorem Simulator - Run Simulator (PowerShell/Windows)
# Run with: powershell -ExecutionPolicy Bypass -File run-simulator.ps1

$ErrorActionPreference = "Stop"

$Success = "Green"
$Warning = "Yellow"
$Error = "Red"
$Info = "Cyan"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

# Check if venv exists
if (-not (Test-Path "venv")) {
    Write-Host "Virtual environment not found. Running install..." -ForegroundColor $Warning
    & ".\install.ps1"
}

# Activate venv
& ".\venv\Scripts\Activate.ps1"

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor $Info
Write-Host "║  CAP Theorem Distributed System Simulator             ║" -ForegroundColor $Info
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor $Info
Write-Host "`nInitializing simulator...`n" -ForegroundColor $Warning

# Run simulator
python simulator.py

Write-Host "`nSimulator execution completed." -ForegroundColor $Success
