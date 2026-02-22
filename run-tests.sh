#!/bin/bash
# CAP Theorem Simulator - Run All Tests (Bash/Linux/macOS)
# Executes the comprehensive test suite

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  CAP Theorem Simulator - Test Suite                   ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if venv exists and activate
if [ -d "venv" ]; then
    echo -e "\n${YELLOW}Activating virtual environment...${NC}"
    source venv/bin/activate
else
    echo -e "${YELLOW}Virtual environment not found. Running install first...${NC}"
    bash install.sh
    source venv/bin/activate
fi

echo -e "\n${BLUE}════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}Running Test Suite${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════${NC}\n"

# Run tests
python3 test_scenarios.py
TEST_RESULT=$?

if [ $TEST_RESULT -eq 0 ]; then
    echo -e "\n${GREEN}════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}✓ All tests passed!${NC}"
    echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
else
    echo -e "\n${RED}════════════════════════════════════════════════════════${NC}"
    echo -e "${RED}✗ Some tests failed${NC}"
    echo -e "${RED}════════════════════════════════════════════════════════${NC}"
    exit 1
fi

echo -e "\n${BLUE}Test Coverage:${NC}"
echo -e "  1. AP Mode - Basic operations"
echo -e "  2. AP Mode - Network partitions"
echo -e "  3. CP Mode - Quorum replication"
echo -e "  4. CP Mode - Partition unavailability"
echo -e "  5. CA Mode - Strong consistency"
echo -e "  6. Node failure and recovery"
echo -e "  7. Performance metrics"

echo -e "\n${BLUE}Next steps:${NC}"
echo -e "  • Run specific test:  python3 test_scenarios.py"
echo -e "  • Run simulator:      python3 simulator.py"
echo -e "  • Read docs:          less ARCHITECTURE.md"
