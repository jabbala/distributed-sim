# CAP Theorem Simulator - Installation Script (PowerShell/Windows)
# Run with: powershell -ExecutionPolicy Bypass -File install.ps1

$ErrorActionPreference = "Stop"

$Success = "Green"
$Warning = "Yellow"
$Error = "Red"
$Info = "Cyan"

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor $Info
Write-Host "║  CAP Theorem Simulator - Installation                 ║" -ForegroundColor $Info
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor $Info

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

# Step 1: Check Python
Write-Host "`n[Step 1] Checking Python 3.8+ ..." -ForegroundColor $Warning
try {
    $PythonVersion = python --version 2>&1
    $VersionMatch = $PythonVersion -match '(\d+\.\d+)'
    if ($VersionMatch) {
        $Version = [version]$matches[1]
        if ($Version -ge [version]"3.8") {
            Write-Host "✓ $PythonVersion available" -ForegroundColor $Success
        } else {
            Write-Host "✗ Python version too old: $Version (need 3.8+)" -ForegroundColor Red
            exit 1
        }
    }
} catch {
    Write-Host "✗ Python not found" -ForegroundColor Red
    Write-Host "  Download from: https://www.python.org/downloads/" -ForegroundColor $Warning
    exit 1
}

# Step 2: Check pip
Write-Host "`n[Step 2] Checking pip..." -ForegroundColor $Warning
try {
    pip --version | Out-Null
    Write-Host "✓ pip available" -ForegroundColor $Success
} catch {
    Write-Host "✗ pip not found - installing..." -ForegroundColor $Warning
    python -m ensurepip --default-pip | Out-Null
    Write-Host "✓ pip installed" -ForegroundColor $Success
}

# Step 3: Create venv
Write-Host "`n[Step 3] Creating Python virtual environment..." -ForegroundColor $Warning
if (-not (Test-Path "venv")) {
    python -m venv venv | Out-Null
    Write-Host "✓ Created venv directory" -ForegroundColor $Success
} else {
    Write-Host "✓ venv already exists" -ForegroundColor $Success
}

# Step 4: Activate venv
Write-Host "`n[Step 4] Activating virtual environment..." -ForegroundColor $Warning
& ".\venv\Scripts\Activate.ps1"
Write-Host "✓ Activated" -ForegroundColor $Success

# Step 5: Upgrade pip
Write-Host "`n[Step 5] Upgrading pip, setuptools, wheel..." -ForegroundColor $Warning
python -m pip install --upgrade pip setuptools wheel | Out-Null
Write-Host "✓ Upgraded" -ForegroundColor $Success

# Step 6: Install requirements
Write-Host "`n[Step 6] Installing dependencies..." -ForegroundColor $Warning
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
    Write-Host "✓ Dependencies installed" -ForegroundColor $Success
} else {
    Write-Host "⚠ requirements.txt not found" -ForegroundColor $Warning
}

# Step 7: Verify installation
Write-Host "`n[Step 7] Verifying installation..." -ForegroundColor $Warning
try {
    python -c "import sys; sys.path.insert(0, '.'); from constants import CAP_Mode; print('OK')" | Out-Null
    Write-Host "✓ All modules importable" -ForegroundColor $Success
} catch {
    Write-Host "✗ Module import failed" -ForegroundColor Red
    exit 1
}

Write-Host "`n════════════════════════════════════════════════════════" -ForegroundColor $Success
Write-Host "✓ Installation completed successfully!" -ForegroundColor $Success
Write-Host "`nNext steps:" -ForegroundColor $Info
Write-Host "  1. Quick start:           powershell -ExecutionPolicy Bypass -File quickstart.ps1"
Write-Host "  2. Run tests:             powershell -ExecutionPolicy Bypass -File run-tests.ps1"
Write-Host "  3. Read documentation:    Get-Content README.md"
Write-Host "`nUseful commands:" -ForegroundColor $Info
Write-Host "  • Run simulator:          python simulator.py"
Write-Host "  • Run all tests:          python test_scenarios.py"
Write-Host "  • List all files:         Get-ChildItem"
Write-Host "  • Deactivate venv:        deactivate"
