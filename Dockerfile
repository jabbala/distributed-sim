# CAP Theorem Simulator - Docker Container
# Build with: docker build -t cap-theorem-simulator .
# Run with: docker run -it cap-theorem-simulator

FROM python:3.11-slim

# Metadata
LABEL maintainer="CAP Theorem Simulator"
LABEL description="Distributed Systems CAP Theorem Simulator"
LABEL version="1.0"

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY . .

# Install Python dependencies
RUN pip install --upgrade pip setuptools wheel && \
    pip install -r requirements.txt

# Create non-root user for security
RUN useradd -m -u 1000 simulator && \
    chown -R simulator:simulator /app

# Switch to non-root user
USER simulator

# Expose port for potential future use
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.path.insert(0, '.'); from constants import CAP_Mode; print('OK')" || exit 1

# Default command runs simulator
CMD ["python", "simulator.py"]

# Additional targets
# Uncomment one of these by adding: docker build --target test -t cap-theorem-test .

# For testing
FROM python:3.11-slim as test
WORKDIR /app
COPY . .
RUN pip install --upgrade pip && pip install -r requirements.txt
USER simulator
CMD ["python", "test_scenarios.py"]

# For development
FROM python:3.11-slim as dev
WORKDIR /app
COPY . .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install pytest black pylint mypy
ENV PYTHONPATH=/app
CMD ["/bin/bash"]
