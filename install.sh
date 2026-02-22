#!/bin/bash
# CAP Theorem Simulator - Installation Script (Bash/Linux/macOS)
# Sets up Python environment and dependencies

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  CAP Theorem Simulator - Installation                 ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check Python
echo -e "\n${YELLOW}[Step 1] Checking Python 3.8+ ...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python3 not found${NC}"
    echo -e "${YELLOW}  Install with: sudo apt-get install python3 python3-pip${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
MIN_VERSION="3.8"
if (( $(echo "$PYTHON_VERSION < $MIN_VERSION" | bc -l) )); then
    echo -e "${RED}✗ Python version too old: $PYTHON_VERSION (need 3.8+)${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $PYTHON_VERSION available${NC}"

# Check pip
echo -e "\n${YELLOW}[Step 2] Checking pip...${NC}"
if ! command -v pip3 &> /dev/null; then
    echo -e "${YELLOW}  Installing pip3...${NC}"
    python3 -m ensurepip --default-pip
fi
echo -e "${GREEN}✓ pip available${NC}"

# Create venv
echo -e "\n${YELLOW}[Step 3] Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Created venv directory${NC}"
else
    echo -e "${GREEN}✓ venv already exists${NC}"
fi

# Activate venv
echo -e "\n${YELLOW}[Step 4] Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Activated${NC}"

# Upgrade pip
echo -e "\n${YELLOW}[Step 5] Upgrading pip, setuptools, wheel...${NC}"
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
echo -e "${GREEN}✓ Upgraded${NC}"

# Install requirements
echo -e "\n${YELLOW}[Step 6] Installing dependencies...${NC}"
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${YELLOW}⚠ requirements.txt not found${NC}"
fi

# Verify installation
echo -e "\n${YELLOW}[Step 7] Verifying installation...${NC}"
if python3 -c "import sys; sys.path.insert(0, '.'); from constants import CAP_Mode" 2>/dev/null; then
    echo -e "${GREEN}✓ All modules importable${NC}"
else
    echo -e "${RED}✗ Module import failed${NC}"
    exit 1
fi

echo -e "\n${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ Installation completed successfully!${NC}"
echo -e "\n${BLUE}Next steps:${NC}"
echo -e "  1. Activate environment:  source venv/bin/activate"
echo -e "  2. Quick start:           bash quickstart.sh"
echo -e "  3. Run tests:             bash run-tests.sh"
echo -e "  4. Read documentation:    less README.md"
echo -e "\n${BLUE}Useful commands:${NC}"
echo -e "  • Run simulator:          python3 simulator.py"
echo -e "  • Run all tests:          python3 test_scenarios.py"
echo -e "  • List all files:         ls -la"
echo -e "  • Deactivate venv:        deactivate"
