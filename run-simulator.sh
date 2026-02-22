#!/bin/bash
# CAP Theorem Simulator - Run Simulator (Bash/Linux/macOS)
# Executes the main distributed systems simulator

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Running install...${NC}"
    bash install.sh
fi

# Activate venv
source venv/bin/activate

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  CAP Theorem Distributed System Simulator             ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo -e "\n${YELLOW}Initializing simulator...${NC}\n"

# Run simulator
python3 simulator.py

echo -e "\n${GREEN}Simulator execution completed.${NC}"
