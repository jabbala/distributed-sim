# CAP Theorem Simulator - Scripts & Deployment Guide

Comprehensive guide to all scripts for installation, deployment, and running the CAP Theorem Simulator.

## Quick Reference

### Windows (PowerShell)
```powershell
# One-command setup and demo
powershell -ExecutionPolicy Bypass -File setup.ps1

# Individual scripts
powershell -ExecutionPolicy Bypass -File install.ps1
powershell -ExecutionPolicy Bypass -File quickstart.ps1
powershell -ExecutionPolicy Bypass -File run-simulator.ps1
powershell -ExecutionPolicy Bypass -File run-tests.ps1
powershell -ExecutionPolicy Bypass -File deploy.ps1
```

### Linux/macOS (Bash)
```bash
# One-command setup
bash setup.sh

# Individual scripts
bash install.sh
bash quickstart.sh
bash run-simulator.sh
bash run-tests.sh
bash deploy.sh
```

### Using Make (Linux/macOS)
```bash
make help          # Show all targets
make install       # Install
make quickstart    # Quick start
make simulator     # Run simulator
make test          # Run tests
make deploy        # Create archive
make clean         # Clean artifacts
```

### Docker
```bash
# Build and run
docker build -t cap-theorem-simulator .
docker run -it cap-theorem-simulator

# Using docker-compose
docker-compose up simulator    # Run simulator
docker-compose up tests        # Run tests
docker-compose up dev          # Dev environment
```

---

## Installation Scripts

### `install.ps1` (PowerShell - Windows)

**Purpose**: Install dependencies and set up Python virtual environment

**Features**:
- Checks Python 3.8+ installation
- Creates Python virtual environment
- Installs pip dependencies
- Verifies module imports
- Color-coded output

**Usage**:
```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

**Output**:
```
[1/7] Checking Python 3.8+
✓ Python 3.11.0 available
[2/7] Checking pip
✓ pip available
[3/7] Creating Python virtual environment
✓ Created venv directory
[4/7] Activating virtual environment
✓ Activated
[5/7] Upgrading pip, setuptools, wheel
✓ Upgraded
[6/7] Installing dependencies
✓ Dependencies installed
[7/7] Verifying installation
✓ All modules importable
```

### `install.sh` (Bash - Linux/macOS)

**Purpose**: Install dependencies and set up Python virtual environment

**Features**:
- Checks Python 3.8+ availability
- Handles multiple package managers (apt, brew)
- Creates and activates venv
- Colored output with progress indicators
- Cross-platform support

**Usage**:
```bash
bash install.sh
```

### `setup.sh` (Bash - Auto-detection)

**Purpose**: Auto-detect OS and run appropriate installation

**Features**:
- Automatic OS detection (Linux, macOS, Windows)
- Installs Python if needed (Linux/macOS)
- Routes to correct install script
- Guides next steps

**Usage**:
```bash
bash setup.sh
```

### `setup.ps1` (PowerShell - Interactive Menu)

**Purpose**: Interactive setup menu for Windows users

**Features**:
- Menu-driven interface
- Multiple setup options
- Docker integration
- Guided workflows

**Menu Options**:
1. Install dependencies + quick start
2. Full installation only
3. Run simulator only
4. Run test suite
5. Deploy/create archive
6. Docker setup
7. Exit

**Usage**:
```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

---

## Quick Start Scripts

### `quickstart.ps1` (PowerShell - Windows)

**Purpose**: One-command setup and run the simulator

**Features**:
- Automatic environment detection
- Creates virtual environment if needed
- Installs dependencies
- Runs complete simulator
- Shows next steps

**Usage**:
```powershell
powershell -ExecutionPolicy Bypass -File quickstart.ps1
```

**Steps**:
```
[1/5] Checking Python installation
[2/5] Creating virtual environment
[3/5] Activating virtual environment
[4/5] Installing dependencies
[5/5] Running simulator
```

### `quickstart.sh` (Bash - Linux/macOS)

**Purpose**: One-command setup and run the simulator

**Features**:
- Checks Python 3.8+
- Creates virtual environment
- Installs dependencies
- Activates environment
- Runs simulator
- Color-coded output

**Usage**:
```bash
bash quickstart.sh
```

---

## Simulator & Testing Scripts

### `run-simulator.ps1` (PowerShell)
Runs the main distributed system simulator

```powershell
powershell -ExecutionPolicy Bypass -File run-simulator.ps1
```

### `run-simulator.sh` (Bash)
Runs the main distributed system simulator

```bash
bash run-simulator.sh
```

### `run-tests.ps1` (PowerShell)
Executes comprehensive test suite (7 test cases)

```powershell
powershell -ExecutionPolicy Bypass -File run-tests.ps1
```

### `run-tests.sh` (Bash)
Executes comprehensive test suite (7 test cases)

```bash
bash run-tests.sh
```

**Test Coverage**:
1. AP Mode - Basic operations
2. AP Mode - Network partitions
3. CP Mode - Quorum replication
4. CP Mode - Partition unavailability
5. CA Mode - Strong consistency
6. Node failure and recovery
7. Performance metrics

---

## Deployment Scripts

### `deploy.ps1` (PowerShell)

**Purpose**: Prepare project for deployment/sharing

**Features**:
- Validates all required files
- Cleans build artifacts
- Creates distribution package
- Generates manifest file
- Prints deployment statistics

**Steps**:
```
[1/5] Validating project files
[2/5] Cleaning build artifacts
[3/5] Creating distribution package
[4/5] Generating manifest
[5/5] Deployment statistics
```

**Output**:
- `dist/` folder with all files
- `MANIFEST.txt` with file list and stats
- Package size and file count

**Usage**:
```powershell
powershell -ExecutionPolicy Bypass -File deploy.ps1
```

### `deploy.sh` (Bash)

**Purpose**: Prepare project for deployment/sharing

**Features**:
- File validation
- Artifact cleanup
- Distribution package creation
- Manifest generation
- Archive creation (tar.gz)

**Output**:
- `dist/` folder
- `MANIFEST.txt`
- `cap_theorem_simulator_TIMESTAMP.tar.gz` archive

**Usage**:
```bash
bash deploy.sh
```

---

## Build System Scripts

### `Makefile` (Linux/macOS)

**Purpose**: Unified build system using make

**Key Targets**:
```makefile
make help           # Show all targets
make install        # Install dependencies
make quickstart     # Quick start
make simulator      # Run simulator
make test           # Run tests
make deploy         # Create deployment archive
make clean          # Clean artifacts
make clean-all      # Clean including venv
make docker-build   # Build Docker image
make docker-run     # Run in Docker
make lint           # Run pylint
make format         # Format code with black
```

**Usage**:
```bash
make quickstart     # Complete setup and run
make test           # Install and run tests
make simulator      # Run the main simulator
```

---

## Container Scripts

### `Dockerfile`

**Purpose**: Container image for the simulator

**Targets**:
- `simulator` (default) - Run main simulator
- `test` - Run test suite
- `dev` - Development environment

**Build**:
```bash
docker build -t cap-theorem-simulator .
```

**Run**:
```bash
docker run -it cap-theorem-simulator
docker run -it cap-theorem-simulator:test python test_scenarios.py
```

### `docker-compose.yml`

**Purpose**: Multi-container orchestration

**Services**:
- `simulator` - Main simulator service
- `tests` - Test suite service
- `dev` - Development environment

**Usage**:
```bash
docker-compose up simulator       # Run simulator
docker-compose up tests           # Run tests
docker-compose up dev             # Dev environment

docker-compose logs -f simulator  # Follow logs
docker-compose down               # Stop all services
```

---

## Script Selection Guide

### I want to...

**Get started immediately**
```bash
# Windows
powershell -ExecutionPolicy Bypass -File quickstart.ps1

# Linux/macOS
bash quickstart.sh

# Automated menu (Windows)
powershell -ExecutionPolicy Bypass -File setup.ps1

# Automated menu (Linux/macOS)
bash setup.sh
```

**Install dependencies only**
```bash
# Windows
powershell -ExecutionPolicy Bypass -File install.ps1

# Linux/macOS
bash install.sh
```

**Run the simulator**
```bash
# Windows
powershell -ExecutionPolicy Bypass -File run-simulator.ps1

# Linux/macOS
bash run-simulator.sh

# Using make
make simulator
```

**Run tests**
```bash
# Windows
powershell -ExecutionPolicy Bypass -File run-tests.ps1

# Linux/macOS
bash run-tests.sh

# Using make
make test
```

**Prepare for deployment**
```bash
# Windows
powershell -ExecutionPolicy Bypass -File deploy.ps1

# Linux/macOS
bash deploy.sh

# Using make
make deploy
```

**Use Docker**
```bash
# Build
docker build -t cap-theorem-simulator .

# Run
docker run -it cap-theorem-simulator
docker-compose up simulator

# Using make
make docker-build
make docker-run
```

---

## Environment Activation

After installation, activate the virtual environment:

### PowerShell (Windows)
```powershell
.\venv\Scripts\Activate.ps1
```

### Bash (Linux/macOS)
```bash
source venv/bin/activate
```

### Verify Activation
```bash
python --version  # Should be 3.8+
which python      # Should show venv path
```

### Deactivate
```bash
deactivate
```

---

## Troubleshooting

### Script Execution Policy Error (Windows)
```powershell
# Run as Administrator
powershell -ExecutionPolicy Bypass -File script.ps1

# Or set policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Permission Denied (Linux/macOS)
```bash
# Make executable
chmod +x *.sh

# Then run
bash script.sh
```

### Python Not Found
- **Windows**: Download from https://www.python.org/downloads/
- **Linux**: `sudo apt-get install python3`
- **macOS**: `brew install python3`

### Virtual Environment Issues
```bash
# Remove and recreate
rm -rf venv
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# or
.\venv\Scripts\Activate.ps1  # Windows
```

### Docker Issues
```bash
# Check Docker installation
docker --version
docker-compose --version

# Build with no cache
docker build --no-cache -t cap-theorem-simulator .
```

---

## Script Execution Flow

```
quickstart.ps1 / quickstart.sh
    ↓
[Check Python]
    ↓
[Create venv]
    ↓
[Activate venv]
    ↓
[Install dependencies]
    ↓
[Run simulator.py]
    ↓
[Display results]
```

---

## Best Practices

1. **Use `setup.ps1` or `setup.sh`** for first-time setup
2. **Use `quickstart`** to verify installation works
3. **Use `run-tests.sh` / `run-tests.ps1`** before deployment
4. **Use `deploy.sh / deploy.ps1`** to create archives
5. **Use Make** for consistent build system on Linux/macOS
6. **Use Docker** for containerized reproducible environments

---

## File Structure

```
project/
├── install.ps1              # Install dependencies (Windows)
├── install.sh               # Install dependencies (Linux/macOS)
├── setup.ps1                # Interactive menu (Windows)
├── setup.sh                 # Auto-detect setup (Linux/macOS)
├── quickstart.ps1           # Quick start (Windows)
├── quickstart.sh            # Quick start (Linux/macOS)
├── run-simulator.ps1        # Run simulator (Windows)
├── run-simulator.sh         # Run simulator (Linux/macOS)
├── run-tests.ps1            # Run tests (Windows)
├── run-tests.sh             # Run tests (Linux/macOS)
├── deploy.ps1               # Deploy (Windows)
├── deploy.sh                # Deploy (Linux/macOS)
├── Makefile                 # Build automation
├── Dockerfile               # Container image
├── docker-compose.yml       # Container orchestration
└── SCRIPTS.md               # This file
```

---

## Advanced Usage

### Custom Environment Variables

```bash
# Set logging level
export LOG_LEVEL=DEBUG
bash quickstart.sh

# Set Python path
export PYTHONPATH="/path/to/project"
python simulator.py
```

### Running in Background

```bash
# Linux/macOS
nohup bash run-simulator.sh > simulator.log 2>&1 &

# Windows
Start-Process powershell -ArgumentList "-NoExit", "-File run-simulator.ps1"
```

### Using with CI/CD

```bash
# GitHub Actions example
- name: Run Tests
  run: |
    bash install.sh
    bash run-tests.sh
```

### Docker Push to Registry

```bash
# Build and tag
docker build -t myregistry/cap-theorem:latest .

# Push
docker push myregistry/cap-theorem:latest

# Pull and run
docker pull myregistry/cap-theorem:latest
docker run -it myregistry/cap-theorem:latest
```

---

Happy deploying! 🚀
