#!/bin/bash
# CAP Theorem Simulator - Deploy Script (Bash/Linux/macOS)
# Prepares the project for production deployment or sharing

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  CAP Theorem Simulator - Deployment Preparation       ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Step 1: Validate files
echo -e "\n${YELLOW}[Step 1] Validating project files...${NC}"
REQUIRED_FILES=(
    "constants.py"
    "node.py"
    "leader.py"
    "replica.py"
    "network.py"
    "client.py"
    "simulator.py"
    "test_scenarios.py"
    "requirements.txt"
    "README.md"
)

MISSING=0
for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "  ${GREEN}✓${NC} $file"
    else
        echo -e "  ${RED}✗${NC} $file (MISSING)"
        MISSING=$((MISSING + 1))
    fi
done

if [ $MISSING -gt 0 ]; then
    echo -e "\n${RED}✗ $MISSING required files missing${NC}"
    exit 1
fi
echo -e "${GREEN}✓ All project files present${NC}"

# Step 2: Clean build artifacts
echo -e "\n${YELLOW}[Step 2] Cleaning build artifacts...${NC}"
rm -rf __pycache__ .pytest_cache *.pyc .coverage
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
echo -e "${GREEN}✓ Cleaned${NC}"

# Step 3: Create distribution
echo -e "\n${YELLOW}[Step 3] Creating distribution package...${NC}"
if [ -d "dist" ]; then
    rm -rf dist
fi
mkdir -p dist

# Copy files
cp constants.py dist/
cp node.py dist/
cp leader.py dist/
cp replica.py dist/
cp network.py dist/
cp client.py dist/
cp simulator.py dist/
cp test_scenarios.py dist/
cp requirements.txt dist/
cp config.yaml dist/
cp README.md dist/
cp QUICKSTART.md dist/
cp ARCHITECTURE.md dist/
cp IMPLEMENTATION_SUMMARY.md dist/
cp *.sh dist/ 2>/dev/null || true
cp *.ps1 dist/ 2>/dev/null || true

echo -e "${GREEN}✓ Package created: dist/${NC}"

# Step 4: Create archive
echo -e "\n${YELLOW}[Step 4] Creating compressed archive...${NC}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
ARCHIVE_NAME="cap_theorem_simulator_${TIMESTAMP}.tar.gz"

tar -czf "$ARCHIVE_NAME" dist/
echo -e "${GREEN}✓ Archive created: $ARCHIVE_NAME${NC}"

# Step 5: Generate manifest
echo -e "\n${YELLOW}[Step 5] Generating manifest...${NC}"
cat > MANIFEST.txt << EOF
CAP Theorem Distributed System Simulator
Generated: $(date)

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
  - install.sh / install.ps1           : Setup dependencies
  - quickstart.sh / quickstart.ps1     : Complete quick start
  - run-simulator.sh / run-simulator.ps1 : Run main simulator
  - run-tests.sh / run-tests.ps1      : Run test suite
  - deploy.sh / deploy.ps1 : Prepare for deployment

REQUIREMENTS:
  - Python 3.8+
  - pip (Python package manager)
  - Dependencies listed in requirements.txt

QUICK START:
  Linux/macOS:
    bash install.sh
    bash quickstart.sh

  Windows:
    powershell -ExecutionPolicy Bypass -File install.ps1
    powershell -ExecutionPolicy Bypass -File quickstart.ps1

FEATURES:
  ✓ Three CAP modes (AP, CP, CA)
  ✓ Leader-replica architecture
  ✓ Network partitions and delays
  ✓ Node failure scenarios
  ✓ Comprehensive test suite
  ✓ Full type hints
  ✓ Extensive documentation

FILE COUNT: $(ls -1 dist/ | wc -l) files
ARCHIVE: $ARCHIVE_NAME
SIZE: $(du -sh dist/ | cut -f1)

EOF
echo -e "${GREEN}✓ Manifest created: MANIFEST.txt${NC}"

# Step 6: Print stats
echo -e "\n${YELLOW}[Step 6] Deployment Statistics...${NC}"
echo -e "  ${GREEN}Python modules:${NC} $(find dist -name '*.py' | wc -l)"
echo -e "  ${GREEN}Documentation:${NC} $(find dist -name '*.md' | wc -l)"
echo -e "  ${GREEN}Scripts:${NC} $(find dist -name '*.sh' -o -name '*.ps1' | wc -l)"
echo -e "  ${GREEN}Config files:${NC} 1"
echo -e "  ${GREEN}Total files:${NC} $(ls -1 dist/ | wc -l)"
echo -e "  ${GREEN}Package size:${NC} $(du -sh dist/ | cut -f1)"
echo -e "  ${GREEN}Archive size:${NC} $(du -sh $ARCHIVE_NAME | cut -f1)"

echo -e "\n${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ Deployment preparation completed!${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"

echo -e "\n${BLUE}Next steps:${NC}"
echo -e "  1. Distribution in: dist/"
echo -e "  2. Archive: $ARCHIVE_NAME"
echo -e "  3. Manifest: MANIFEST.txt"
echo -e "  4. Deploy to production or share the archive"
echo -e "  5. Recipients can extract and run: bash install.sh && bash quickstart.sh"
