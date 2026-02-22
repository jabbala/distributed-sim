# CAP Theorem Simulator - Deploy Script (PowerShell/Windows)
# Run with: powershell -ExecutionPolicy Bypass -File deploy.ps1

$ErrorActionPreference = "Stop"

$Success = "Green"
$Warning = "Yellow"
$Error = "Red"
$Info = "Cyan"

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor $Info
Write-Host "║  CAP Theorem Simulator - Deployment Preparation       ║" -ForegroundColor $Info
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor $Info

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

# Step 1: Validate files
Write-Host "`n[Step 1] Validating project files..." -ForegroundColor $Warning
$RequiredFiles = @(
    "constants.py",
    "node.py",
    "leader.py",
    "replica.py",
    "network.py",
    "client.py",
    "simulator.py",
    "test_scenarios.py",
    "requirements.txt",
    "README.md"
)

$Missing = 0
foreach ($file in $RequiredFiles) {
    if (Test-Path $file) {
        Write-Host "  $(Write-Host '✓' -ForegroundColor $Success) $file"
    } else {
        Write-Host "  $(Write-Host '✗' -ForegroundColor Red) $file (MISSING)"
        $Missing++
    }
}

if ($Missing -gt 0) {
    Write-Host "`n✗ $Missing required files missing" -ForegroundColor Red
    exit 1
}
Write-Host "✓ All project files present" -ForegroundColor $Success

# Step 2: Clean build artifacts
Write-Host "`n[Step 2] Cleaning build artifacts..." -ForegroundColor $Warning
if (Test-Path "__pycache__") { Remove-Item "__pycache__" -Recurse -Force }
if (Test-Path ".pytest_cache") { Remove-Item ".pytest_cache" -Recurse -Force }
Get-ChildItem -Filter "*.pyc" -Recurse | Remove-Item -Force -ErrorAction SilentlyContinue
Write-Host "✓ Cleaned" -ForegroundColor $Success

# Step 3: Create distribution
Write-Host "`n[Step 3] Creating distribution package..." -ForegroundColor $Warning
if (Test-Path "dist") { Remove-Item "dist" -Recurse -Force }
New-Item -ItemType Directory -Path "dist" -Force | Out-Null

# Copy files
$FilesToCopy = @(
    "constants.py", "node.py", "leader.py", "replica.py", "network.py",
    "client.py", "simulator.py", "test_scenarios.py", "requirements.txt",
    "config.yaml", "README.md", "QUICKSTART.md", "ARCHITECTURE.md",
    "IMPLEMENTATION_SUMMARY.md"
)

foreach ($file in $FilesToCopy) {
    if (Test-Path $file) {
        Copy-Item $file "dist\" -Force
    }
}

# Copy scripts
Get-ChildItem -Filter "*.sh" | ForEach-Object { Copy-Item $_.FullName "dist\" -Force -ErrorAction SilentlyContinue }
Get-ChildItem -Filter "*.ps1" | ForEach-Object { Copy-Item $_.FullName "dist\" -Force -ErrorAction SilentlyContinue }

Write-Host "✓ Package created: dist/" -ForegroundColor $Success

# Step 4: Create manifest
Write-Host "`n[Step 4] Generating manifest..." -ForegroundColor $Warning
$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$FileCount = (Get-ChildItem "dist" | Measure-Object).Count
$Size = (Get-ChildItem "dist" -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB

$Manifest = @"
CAP Theorem Distributed System Simulator
Generated: $Timestamp

CORE FILES:
  - constants.py         : Enumerations and type definitions
  - node.py              : Base Node class
  - leader.py            : Leader node implementation
  - replica.py           : Replica node implementation
  - network.py           : Network communication layer
  - client.py            : Client interface
  - simulator.py         : Main simulator engine

TEST & VALIDATION:
  - test_scenarios.py    : Comprehensive test suite (7 test cases)
  - config.yaml          : Configuration file

DOCUMENTATION:
  - README.md            : Complete reference guide
  - QUICKSTART.md        : Quick start guide
  - ARCHITECTURE.md      : Architecture and design patterns
  - IMPLEMENTATION_SUMMARY.md : Features and best practices

DEPLOYMENT SCRIPTS:
  - install.ps1           : Setup dependencies
  - quickstart.ps1        : Complete quick start
  - run-simulator.ps1     : Run main simulator
  - run-tests.ps1         : Run test suite
  - deploy.ps1            : Prepare for deployment

REQUIREMENTS:
  - Python 3.8+
  - pip (Python package manager)
  - Dependencies listed in requirements.txt

QUICK START (Windows):
  powershell -ExecutionPolicy Bypass -File install.ps1
  powershell -ExecutionPolicy Bypass -File quickstart.ps1

QUICK START (Linux/macOS):
  bash install.sh
  bash quickstart.sh

FEATURES:
  ✓ Three CAP modes (AP, CP, CA)
  ✓ Leader-replica architecture
  ✓ Network partitions and delays
  ✓ Node failure scenarios
  ✓ Comprehensive test suite
  ✓ Full type hints
  ✓ Extensive documentation

FILE COUNT: $FileCount files
PACKAGE SIZE: $([math]::Round($Size, 2)) MB

"@

$Manifest | Out-File "MANIFEST.txt" -Encoding UTF8
Write-Host "✓ Manifest created: MANIFEST.txt" -ForegroundColor $Success

# Step 5: Print stats
Write-Host "`n[Step 5] Deployment Statistics..." -ForegroundColor $Warning
$PyCount = (Get-ChildItem "dist" -Filter "*.py" | Measure-Object).Count
$DocCount = (Get-ChildItem "dist" -Filter "*.md" | Measure-Object).Count
$ScriptCount = @(Get-ChildItem "dist" -Filter "*.sh") + @(Get-ChildItem "dist" -Filter "*.ps1") | Measure-Object | ForEach-Object Count
Write-Host "  Python modules: $PyCount"
Write-Host "  Documentation: $DocCount"
Write-Host "  Scripts: $ScriptCount"
Write-Host "  Config files: 1"
Write-Host "  Total files: $FileCount"
Write-Host "  Package size: $([math]::Round($Size, 2)) MB"

Write-Host "`n════════════════════════════════════════════════════════" -ForegroundColor $Success
Write-Host "✓ Deployment preparation completed!" -ForegroundColor $Success
Write-Host "════════════════════════════════════════════════════════" -ForegroundColor $Success

Write-Host "`nNext steps:" -ForegroundColor $Info
Write-Host "  1. Distribution in: dist\"
Write-Host "  2. Manifest: MANIFEST.txt"
Write-Host "  3. Deploy to production or share the dist folder"
Write-Host "  4. Recipients can run: powershell -ExecutionPolicy Bypass -File install.ps1"
