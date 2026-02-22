# CAP Theorem Simulator - Complete Setup Script (PowerShell/Windows)
# Run with: powershell -ExecutionPolicy Bypass -File setup.ps1

$ErrorActionPreference = "Stop"

$Success = "Green"
$Warning = "Yellow"
$Error = "Red"
$Info = "Cyan"

function Show-Menu {
    Write-Host ""
    Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor $Info
    Write-Host "║  CAP Theorem Simulator - Setup Menu                   ║" -ForegroundColor $Info
    Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor $Info
    Write-Host ""
    Write-Host "Select an option:" -ForegroundColor $Info
    Write-Host "  1) Install dependencies and quick start"
    Write-Host "  2) Full installation only"
    Write-Host "  3) Run simulator only"
    Write-Host "  4) Run test suite"
    Write-Host "  5) Deploy/prepare archive"
    Write-Host "  6) Docker setup (if Docker installed)"
    Write-Host "  7) Exit"
    Write-Host ""
}

function Install-Dependencies {
    Write-Host "`nRunning installation..." -ForegroundColor $Warning
    & ".\install.ps1"
}

function Quick-Start {
    Write-Host "`nRunning quick start..." -ForegroundColor $Warning
    & ".\quickstart.ps1"
}

function Run-Simulator {
    Write-Host "`nRunning simulator..." -ForegroundColor $Warning
    & ".\run-simulator.ps1"
}

function Run-Tests {
    Write-Host "`nRunning tests..." -ForegroundColor $Warning
    & ".\run-tests.ps1"
}

function Deploy {
    Write-Host "`nPreparing deployment..." -ForegroundColor $Warning
    & ".\deploy.ps1"
}

function Setup-Docker {
    Write-Host "`nSetting up Docker..." -ForegroundColor $Warning
    
    # Check if Docker installed
    try {
        docker --version | Out-Null
        Write-Host "✓ Docker found" -ForegroundColor $Success
    } catch {
        Write-Host "✗ Docker not found. Please install Docker Desktop for Windows" -ForegroundColor Red
        Write-Host "  Download: https://www.docker.com/products/docker-desktop" -ForegroundColor $Warning
        return
    }
    
    Write-Host "`nDocker options:" -ForegroundColor $Info
    Write-Host "  1) Build simulator image"
    Write-Host "  2) Run simulator container"
    Write-Host "  3) Run test container"
    Write-Host "  4) Use docker-compose"
    Write-Host "  5) Back to main menu"
    
    $choice = Read-Host "Select option"
    
    switch ($choice) {
        "1" {
            Write-Host "`nBuilding Docker image..." -ForegroundColor $Warning
            docker build -t cap-theorem-simulator .
            Write-Host "✓ Image built" -ForegroundColor $Success
        }
        "2" {
            Write-Host "`nRunning simulator container..." -ForegroundColor $Warning
            docker run -it cap-theorem-simulator
        }
        "3" {
            Write-Host "`nRunning test container..." -ForegroundColor $Warning
            docker run -it cap-theorem-simulator:test python test_scenarios.py
        }
        "4" {
            Write-Host "`nStarting with docker-compose..." -ForegroundColor $Warning
            Write-Host "  1) Run simulator"
            Write-Host "  2) Run tests"
            Write-Host "  3) Run dev environment"
            $dc_choice = Read-Host "Select"
            
            switch ($dc_choice) {
                "1" { docker-compose up simulator }
                "2" { docker-compose up tests }
                "3" { docker-compose up -d dev; docker-compose exec dev bash }
                default { Write-Host "Invalid choice" -ForegroundColor Red }
            }
        }
        "5" { Show-Menu }
        default { Write-Host "Invalid choice" -ForegroundColor Red }
    }
}

# Main loop
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

do {
    Show-Menu
    $choice = Read-Host "Enter choice (1-7)"
    
    switch ($choice) {
        "1" {
            Install-Dependencies
            Read-Host "`nPress Enter after installation completes"
            Quick-Start
        }
        "2" {
            Install-Dependencies
        }
        "3" {
            Run-Simulator
        }
        "4" {
            Run-Tests
        }
        "5" {
            Deploy
        }
        "6" {
            Setup-Docker
        }
        "7" {
            Write-Host "`nExit. Thank you for using CAP Theorem Simulator!" -ForegroundColor $Success
            exit 0
        }
        default {
            Write-Host "Invalid choice. Please try again." -ForegroundColor Red
        }
    }
    
    Write-Host ""
    Read-Host "Press Enter to continue"
    
} while ($true)
