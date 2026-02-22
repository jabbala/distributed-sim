.PHONY: help install quickstart test simulator deploy clean docker docker-build docker-run docker-test docker-dev

# CAP Theorem Simulator - Makefile
# Usage: make [target]

VENV_DIR := venv
PYTHON := python3
PIP := pip
SHELL := /bin/bash

help:
	@echo "CAP Theorem Simulator - Available targets:"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install          - Install dependencies (create venv)"
	@echo "  make quickstart       - Quick start (install + run)"
	@echo "  make setup            - Complete setup with OS detection"
	@echo ""
	@echo "Running:"
	@echo "  make simulator        - Run the main simulator"
	@echo "  make test             - Run test suite"
	@echo "  make test-verbose     - Run tests with verbose output"
	@echo ""
	@echo "Deployment:"
	@echo "  make deploy           - Prepare for deployment (create archive)"
	@echo "  make clean            - Clean build artifacts"
	@echo "  make clean-all        - Clean everything including venv"
	@echo ""
	@echo "Docker:"
	@echo "  make docker           - Show Docker commands"
	@echo "  make docker-build     - Build Docker image"
	@echo "  make docker-run       - Run simulator in Docker"
	@echo "  make docker-test      - Run tests in Docker"
	@echo ""
	@echo "Development:"
	@echo "  make lint             - Run linter (pylint)"
	@echo "  make type-check       - Run type checker (mypy)"
	@echo "  make format           - Format code (black)"

install:
	@bash install.sh

quickstart:
	@bash quickstart.sh

setup:
	@bash setup.sh

simulator:
	@bash run-simulator.sh

test:
	@bash run-tests.sh

test-verbose:
	@[ -d "$(VENV_DIR)" ] || bash install.sh
	@source $(VENV_DIR)/bin/activate && python test_scenarios.py -v

deploy:
	@bash deploy.sh

clean:
	@echo "Cleaning build artifacts..."
	@rm -rf __pycache__ .pytest_cache .coverage .mypy_cache
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete

clean-all: clean
	@echo "Removing virtual environment..."
	@rm -rf $(VENV_DIR)
	@rm -rf dist

docker:
	@echo "Docker commands:"
	@echo "  docker build -t cap-theorem-simulator ."
	@echo "  docker run -it cap-theorem-simulator"
	@echo "  docker run -it cap-theorem-simulator:test python test_scenarios.py"
	@echo ""
	@echo "Docker Compose:"
	@echo "  docker-compose up simulator      # Run simulator"
	@echo "  docker-compose up tests          # Run tests"
	@echo "  docker-compose up dev            # Run dev environment"

docker-build:
	@echo "Building Docker image..."
	@docker build -t cap-theorem-simulator .
	@echo "✓ Image built successfully"

docker-run:
	@echo "Running simulator in Docker..."
	@docker run -it cap-theorem-simulator

docker-test:
	@echo "Running tests in Docker..."
	@docker run -it cap-theorem-simulator:test python test_scenarios.py

docker-dev:
	@echo "Starting dev environment..."
	@docker-compose up -d dev
	@docker-compose exec dev bash

lint:
	@echo "Running pylint..."
	@source $(VENV_DIR)/bin/activate && pylint *.py || true

type-check:
	@echo "Running mypy type checking..."
	@source $(VENV_DIR)/bin/activate && mypy *.py --ignore-missing-imports || true

format:
	@echo "Formatting code with black..."
	@source $(VENV_DIR)/bin/activate && black *.py

.DEFAULT_GOAL := help
