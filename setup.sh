#!/bin/bash
# CAP Theorem Simulator - Complete Setup Script (Bash)
# Detects OS and runs appropriate installation

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  CAP Theorem Simulator - Complete Setup                ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
    PACKAGE_MANAGER="apt"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
    PACKAGE_MANAGER="brew"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    OS="Windows"
    echo -e "${YELLOW}On Windows, please use: powershell -ExecutionPolicy Bypass -File setup.ps1${NC}"
    exit 1
else
    OS="Unknown"
fi

echo -e "${YELLOW}Detected OS: $OS${NC}\n"

# Check and install Python if needed
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}Python3 not found. Installing...${NC}"
    
    if [ "$PACKAGE_MANAGER" = "apt" ]; then
        sudo apt-get update
        sudo apt-get install -y python3 python3-pip python3-venv
    elif [ "$PACKAGE_MANAGER" = "brew" ]; then
        brew install python3
    fi
fi

# Run actual install
echo -e "\n${YELLOW}Starting installation...${NC}"
bash install.sh

echo -e "\n${GREEN}Setup completed! You can now run:${NC}"
echo -e "  ${BLUE}bash quickstart.sh${NC}  - Run complete demo"
echo -e "  ${BLUE}bash run-tests.sh${NC}   - Run test suite"
