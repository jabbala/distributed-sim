# CAP Theorem Simulator - Run All Tests (PowerShell/Windows)
# Run with: powershell -ExecutionPolicy Bypass -File run-tests.ps1

$ErrorActionPreference = "Stop"

$Success = "Green"
$Warning = "Yellow"
$Error = "Red"
$Info = "Cyan"

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor $Info
Write-Host "║  CAP Theorem Simulator - Test Suite                   ║" -ForegroundColor $Info
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor $Info

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

# Check if venv exists and activate
if (Test-Path "venv") {
    Write-Host "`nActivating virtual environment..." -ForegroundColor $Warning
    & ".\venv\Scripts\Activate.ps1"
} else {
    Write-Host "`nVirtual environment not found. Running install first..." -ForegroundColor $Warning
    & ".\install.ps1"
}

Write-Host "`n════════════════════════════════════════════════════════" -ForegroundColor $Info
Write-Host "Running Test Suite" -ForegroundColor $Info
Write-Host "════════════════════════════════════════════════════════`n" -ForegroundColor $Info

# Run tests
try {
    python test_scenarios.py
    $TestResult = $LASTEXITCODE
    
    if ($TestResult -eq 0) {
        Write-Host "`n════════════════════════════════════════════════════════" -ForegroundColor $Success
        Write-Host "✓ All tests passed!" -ForegroundColor $Success
        Write-Host "════════════════════════════════════════════════════════" -ForegroundColor $Success
    } else {
        Write-Host "`n════════════════════════════════════════════════════════" -ForegroundColor Red
        Write-Host "✗ Some tests failed" -ForegroundColor Red
        Write-Host "════════════════════════════════════════════════════════" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "✗ Error running tests: $_" -ForegroundColor Red
    exit 1
}

Write-Host "`nTest Coverage:" -ForegroundColor $Info
Write-Host "  1. AP Mode - Basic operations" -ForegroundColor $Success
Write-Host "  2. AP Mode - Network partitions" -ForegroundColor $Success
Write-Host "  3. CP Mode - Quorum replication" -ForegroundColor $Success
Write-Host "  4. CP Mode - Partition unavailability" -ForegroundColor $Success
Write-Host "  5. CA Mode - Strong consistency" -ForegroundColor $Success
Write-Host "  6. Node failure and recovery" -ForegroundColor $Success
Write-Host "  7. Performance metrics" -ForegroundColor $Success

Write-Host "`nNext steps:" -ForegroundColor $Info
Write-Host "  • Run specific test:  python test_scenarios.py"
Write-Host "  • Run simulator:      python simulator.py"
Write-Host "  • Read docs:          Get-Content ARCHITECTURE.md"
