# CAP Theorem Simulator - Documentation Navigation Guide

Welcome to the CAP Theorem Distributed System Simulator! This guide helps you navigate the documentation and scripts.

## 🎯 Start Here

**New to the project?** → Start with one of these:
1. [Quick Start Guide](QUICKSTART.md) - 5 minutes to running simulator
2. [Project Summary](PROJECT_SUMMARY.md) - Overview of everything

**Want to understand the code?** → Read these in order:
1. [README.md](README.md) - Complete reference
2. [ARCHITECTURE.md](ARCHITECTURE.md) - Design & visual diagrams
3. [Source code](simulator.py) - Well-documented implementation

**Looking for deployment info?** → Check these:
1. [SCRIPTS.md](SCRIPTS.md) - All scripts explained
2. [Installation Options](#installation-options) - See below

---

## 📚 Documentation Files

### Quick References
| Document | Length | Content |
|----------|--------|---------|
| [QUICKSTART.md](QUICKSTART.md) | ~200 lines | **5-min setup, common commands, troubleshooting** |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | ~300 lines | **Complete project overview, file structure, workflows** |
| [README.md](README.md) | ~500 lines | **Full reference, usage examples, CAP trade-offs** |

### Deep Dives
| Document | Length | Content |
|----------|--------|---------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | ~400 lines | **Data flows, state machines, design patterns, visual diagrams** |
| [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | ~300 lines | **Features, best practices, code quality, learning outcomes** |
| [SCRIPTS.md](SCRIPTS.md) | ~500 lines | **Script documentation, deployment guide, CI/CD integration** |

### Source Code (All well-documented)
| File | Lines | Purpose |
|------|-------|---------|
| [constants.py](constants.py) | 80 | Enumerations and types |
| [node.py](node.py) | 220 | Base node class |
| [leader.py](leader.py) | 180 | Leader implementation |
| [replica.py](replica.py) | 160 | Replica implementation |
| [network.py](network.py) | 280 | Network layer |
| [client.py](client.py) | 160 | Client interface |
| [simulator.py](simulator.py) | 400 | Main simulator |
| [test_scenarios.py](test_scenarios.py) | 600 | Test suite |

---

## 🔧 Installation & Deployment

### Choose Your Path

#### Path A: Quick Start (Recommended for beginners)
```powershell
# Windows - PowerShell
powershell -ExecutionPolicy Bypass -File quickstart.ps1

# Linux/macOS - Bash
bash quickstart.sh
```
**Takes**: 2-3 minutes | **Result**: Simulator running

#### Path B: Interactive Menu (Good for exploring options)
```powershell
# Windows
powershell -ExecutionPolicy Bypass -File setup.ps1

# Linux/macOS
bash setup.sh
```
**Takes**: 5 minutes | **Result**: Full setup with choices

#### Path C: Manual Installation (For developers)
```bash
# Step 1: Install
bash install.sh        # Linux/macOS
# or
powershell -ExecutionPolicy Bypass -File install.ps1  # Windows

# Step 2: Run what you want
bash quickstart.sh     # Run simulator
bash run-tests.sh      # Run tests
bash deploy.sh         # Deploy
```

#### Path D: Docker (For containerized environments)
```bash
docker build -t cap-theorem-simulator .
docker run -it cap-theorem-simulator
# or
docker-compose up simulator
```

#### Path E: Make (For Linux/macOS developers)
```bash
make help              # See all targets
make quickstart        # Setup + run
make test              # Install + test
make deploy            # Create archive
```

---

## 📖 Documentation by Use Case

### "I want to understand CAP theorem"
1. Read: [README.md](README.md) CAP Theorem Trade-offs section
2. Read: [ARCHITECTURE.md](ARCHITECTURE.md) "CAP Mode Behavior Matrix"
3. Run: `bash quickstart.sh` to see it in action

### "I want to learn distributed systems design"
1. Read: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) Best Practices
2. Read: [ARCHITECTURE.md](ARCHITECTURE.md) - All design sections
3. Study: Source code in this order: constants.py → node.py → simulator.py

### "I want to use this for teaching"
1. Setup: [QUICKSTART.md](QUICKSTART.md) - Get environment ready
2. Teach: [ARCHITECTURE.md](ARCHITECTURE.md) - Show diagrams
3. Demo: Run scenarios in [simulator.py](simulator.py)
4. Assign: Modify [test_scenarios.py](test_scenarios.py) as exercises

### "I want to deploy to production"
1. Read: [SCRIPTS.md](SCRIPTS.md) Deployment section
2. Run: `bash deploy.sh` (Linux/macOS) or `powershell -ExecutionPolicy Bypass -File deploy.ps1` (Windows)
3. Use: Docker with [Dockerfile](Dockerfile) + [docker-compose.yml](docker-compose.yml)

### "I want to extend the simulator"
1. Understand: [ARCHITECTURE.md](ARCHITECTURE.md) Extension Points section
2. Review: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Code patterns
3. Code: Add features to [simulator.py](simulator.py)
4. Test: Add cases to [test_scenarios.py](test_scenarios.py)

### "I'm having problems"
1. Check: [QUICKSTART.md](QUICKSTART.md) Troubleshooting section
2. Check: [SCRIPTS.md](SCRIPTS.md) Troubleshooting section
3. Debug: Review [README.md](README.md) Common Issues

---

## 🎬 Step-by-Step Tutorials

### Tutorial 1: First Time Setup (10 minutes)
```
1. Choose your OS → Windows / Linux / macOS / Docker
2. Run appropriate quickstart script (see above)
3. See simulator run and show results
4. Read QUICKSTART.md for next steps
```

### Tutorial 2: Understanding the Code (30 minutes)
```
1. Skim IMPLEMENTATION_SUMMARY.md (5 min)
2. Read ARCHITECTURE.md - Data Flow Diagrams (10 min)
3. Review constants.py + node.py (10 min)
4. Run simulator and trace output (5 min)
```

### Tutorial 3: Running Tests (15 minutes)
```
1. Run: bash run-tests.sh
2. Read: SCRIPTS.md - Test Coverage section
3. Review: test_scenarios.py - Any test
4. Understand: CAP mode being tested
```

### Tutorial 4: Modifying Behavior (20 minutes)
```
1. Edit: config.yaml (change network settings)
2. Run: python simulator.py
3. Observe: Different behavior
4. Read: ARCHITECTURE.md - CAP Mode Decision Trees
```

### Tutorial 5: Deployment (15 minutes)
```
1. Run: bash deploy.sh (Linux/macOS) 
        powershell -File deploy.ps1 (Windows)
2. Check: dist/ folder created
3. Share: MANIFEST.txt + archive
4. Test: Have someone else extract and run
```

---

## 📊 Navigation by Document Type

### For Beginners
1. [QUICKSTART.md](QUICKSTART.md) ← Start here
2. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) ← Overview
3. [README.md](README.md) ← Complete guide

### For Intermediate Users
1. [ARCHITECTURE.md](ARCHITECTURE.md) ← Understand design
2. [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) ← See patterns
3. Source code ← Review implementation

### For Advanced Users
1. [Source code](simulator.py) ← Deep dive
2. [ARCHITECTURE.md](ARCHITECTURE.md) - Extension Points ← Extend
3. [test_scenarios.py](test_scenarios.py) ← Add tests

### For Deployment
1. [SCRIPTS.md](SCRIPTS.md) ← Script reference
2. [Dockerfile](Dockerfile) ← Container setup
3. [docker-compose.yml](docker-compose.yml) ← Orchestration

---

## 🎯 Quick Links by Feature

### CAP Theorem Understanding
- Overview: [README.md](README.md#cap-theorem-trade-offs)
- Matrix: [ARCHITECTURE.md](ARCHITECTURE.md#cap-mode-behavior-matrix)
- Examples: [README.md](README.md#usage-examples)

### Installation & Setup
- Quickstart: [QUICKSTART.md](QUICKSTART.md)
- Scripts: [SCRIPTS.md](SCRIPTS.md#installation-scripts)
- Docker: [SCRIPTS.md](SCRIPTS.md#container-scripts)

### Code Understanding
- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
- Best Practices: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
- Data Flow: [ARCHITECTURE.md](ARCHITECTURE.md#data-flow-diagrams)

### Running & Testing
- Run Simulator: [SCRIPTS.md](SCRIPTS.md#simulator--testing-scripts)
- Run Tests: [test_scenarios.py](test_scenarios.py)
- Test Guide: [README.md](README.md#test-scenarios)

### Deployment
- Deploy Guide: [SCRIPTS.md](SCRIPTS.md#deployment-scripts)
- Docker: [SCRIPTS.md](SCRIPTS.md#container-scripts)
- CI/CD: [SCRIPTS.md](SCRIPTS.md#using-with-ci--cd)

---

## 💡 Getting Help

### Common Questions

**Q: Where do I start?**
A: → [QUICKSTART.md](QUICKSTART.md)

**Q: How does CAP theorem work?**
A: → [README.md](README.md#cap-theorem-trade-offs) + [ARCHITECTURE.md](ARCHITECTURE.md#cap-mode-behavior-matrix)

**Q: What are all the scripts?**
A: → [SCRIPTS.md](SCRIPTS.md#script-selection-guide)

**Q: How do I deploy?**
A: → [SCRIPTS.md](SCRIPTS.md#deployment-scripts) + [SCRIPTS.md](SCRIPTS.md#docker)

**Q: How do I extend this?**
A: → [ARCHITECTURE.md](ARCHITECTURE.md#extension-points)

**Q: What's the code quality?**
A: → [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md#best-practices-implemented)

**Q: I have an error, what do I do?**
A: → [QUICKSTART.md](QUICKSTART.md#troubleshooting) + [SCRIPTS.md](SCRIPTS.md#troubleshooting)

---

## 📋 Complete File Index

### Documentation (6 files)
- [README.md](README.md) - Complete reference
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [ARCHITECTURE.md](ARCHITECTURE.md) - Architecture & diagrams
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Features & practices
- [SCRIPTS.md](SCRIPTS.md) - Scripts documentation
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Project overview
- **[INDEX.md](INDEX.md)** - This file

### Source Code (7 modules + 1 test)
- [constants.py](constants.py) - Types & enums
- [node.py](node.py) - Base node
- [leader.py](leader.py) - Leader node
- [replica.py](replica.py) - Replica node
- [network.py](network.py) - Network layer
- [client.py](client.py) - Client interface
- [simulator.py](simulator.py) - Main simulator
- [test_scenarios.py](test_scenarios.py) - Tests

### Setup Scripts (12 scripts + Makefile)
- **Windows**: setup.ps1, install.ps1, quickstart.ps1, run-simulator.ps1, run-tests.ps1, deploy.ps1
- **Unix**: setup.sh, install.sh, quickstart.sh, run-simulator.sh, run-tests.sh, deploy.sh
- **Build**: Makefile

### Container & Config (4 files)
- [Dockerfile](Dockerfile) - Container image
- [docker-compose.yml](docker-compose.yml) - Orchestration
- [config.yaml](config.yaml) - Configuration
- [requirements.txt](requirements.txt) - Dependencies

### Project Config (2 files)
- [.gitignore](.gitignore) - Git excludes
- [INDEX.md](INDEX.md) - This navigation guide

---

## 🚀 Recommended Reading Order

### For Quick Understanding (30 minutes)
1. [QUICKSTART.md](QUICKSTART.md) - 5 min
2. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - 10 min
3. [README.md](README.md) CAP section - 10 min
4. Run: `bash quickstart.sh` - 5 min

### For Implementation Understanding (2 hours)
1. [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - 30 min
2. [ARCHITECTURE.md](ARCHITECTURE.md) - 45 min
3. Review [simulator.py](simulator.py) - 20 min
4. Run: `bash run-tests.sh` - 15 min
5. Read [test_scenarios.py](test_scenarios.py) - 10 min

### For Complete Mastery (1 day)
1. Read all documentation - 3 hours
2. Study all source code - 3 hours
3. Run all scenarios and tests - 1 hour
4. Try modifying and extending - 2 hours
5. Deploy and test in Docker - 1 hour

---

## 🎓 Learning Paths

### Path: Learn Distributed Systems
```
QUICKSTART.md 
    → README.md (CAP section)
    → ARCHITECTURE.md (all diagrams)
    → node.py, leader.py, replica.py (source)
    → test_scenarios.py (understand tests)
```

### Path: Understand Implementation
```
PROJECT_SUMMARY.md
    → IMPLEMENTATION_SUMMARY.md
    → ARCHITECTURE.md
    → simulator.py (main logic)
    → constants.py → network.py (details)
```

### Path: Deploy to Production
```
QUICKSTART.md
    → SCRIPTS.md (deployment section)
    → Dockerfile + docker-compose.yml
    → deploy.sh / deploy.ps1
    → Production environment
```

### Path: Teach Others
```
QUICKSTART.md (get ready)
    → ARCHITECTURE.md (show diagrams)
    → simulator.py (explain code)
    → test_scenarios.py (run examples)
    → README.md (CAP trade-offs)
```

---

## ✅ Before You Start

Make sure you have:
- ✅ Python 3.8+ installed
- ✅ Internet connection (to download dependencies)
- ✅10 minutes for quick start
- ✅ PowerShell (Windows) or Bash (Linux/macOS)

---

## 🎬 Next Steps

Choose one:

1. **I want to see it running** → [QUICKSTART.md](QUICKSTART.md)
2. **I want to understand CAP** → [README.md](README.md#cap-theorem-trade-offs)
3. **I want to understand the code** → [ARCHITECTURE.md](ARCHITECTURE.md)
4. **I want to deploy it** → [SCRIPTS.md](SCRIPTS.md#deployment-scripts)
5. **I want to teach with it** → [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
6. **I want complete overview** → [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

---

**Happy learning! 📚 Start with [QUICKSTART.md](QUICKSTART.md) for fastest results.** 🚀
