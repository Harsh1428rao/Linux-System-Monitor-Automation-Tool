#!/bin/bash
# setup.sh - Automated provisioning script
# Installs dependencies and configures Linux System Monitor on a fresh Linux environment.
# Usage: bash setup.sh

set -e  # Exit immediately on error

BOLD="\033[1m"
GREEN="\033[0;32m"
YELLOW="\033[0;33m"
RED="\033[0;31m"
RESET="\033[0m"

log()    { echo -e "${GREEN}[INFO]${RESET}  $1"; }
warn()   { echo -e "${YELLOW}[WARN]${RESET}  $1"; }
error()  { echo -e "${RED}[ERROR]${RESET} $1"; exit 1; }

echo -e "${BOLD}========================================"
echo -e "  Linux System Monitor - Setup Script"
echo -e "========================================${RESET}"

# ── Step 1: Check OS ─────────────────────────────────────────────────────────
log "Checking operating system..."
if [[ ! -f /proc/version ]]; then
    error "This tool requires a Linux system with /proc filesystem."
fi
log "Linux detected: $(uname -r)"

# ── Step 2: Check Python ─────────────────────────────────────────────────────
log "Checking Python installation..."
if ! command -v python3 &>/dev/null; then
    warn "Python3 not found. Attempting to install..."
    sudo apt-get update -qq && sudo apt-get install -y python3 python3-pip || \
        error "Failed to install Python3. Please install manually."
fi
PYTHON_VERSION=$(python3 --version)
log "Found $PYTHON_VERSION"

# ── Step 3: Install Python dependencies ─────────────────────────────────────
log "Installing Python dependencies..."
if command -v pip3 &>/dev/null; then
    pip3 install flask --quiet
else
    python3 -m pip install flask --quiet
fi
log "Dependencies installed."

# ── Step 4: Create log directory ─────────────────────────────────────────────
log "Creating log directory..."
mkdir -p logs
log "Log directory ready at ./logs/"

# ── Step 5: Set permissions ───────────────────────────────────────────────────
log "Setting file permissions..."
chmod +x daemon.sh 2>/dev/null || true
log "Permissions set."

# ── Step 6: Verify /proc access ──────────────────────────────────────────────
log "Verifying /proc filesystem access..."
for f in /proc/stat /proc/meminfo /proc/uptime; do
    if [[ ! -r "$f" ]]; then
        error "Cannot read $f — required for metrics collection."
    fi
done
log "/proc filesystem accessible."

# ── Done ─────────────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}${GREEN}Setup complete!${RESET}"
echo ""
echo -e "  Start the API server:       ${BOLD}python3 app.py${RESET}"
echo -e "  Run a one-shot snapshot:    ${BOLD}python3 cli.py${RESET}"
echo -e "  Run continuous monitoring:  ${BOLD}bash daemon.sh${RESET}"
echo ""
