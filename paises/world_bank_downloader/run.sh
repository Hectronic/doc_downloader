#!/bin/bash
# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# World Bank Downloader Helper Script

VENV_DIR="venv"
SCRIPT_NAME="downloader.py"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}World Bank Data Downloader Setup${NC}"

# Check if python3 is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 is not installed.${NC}"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Install dependencies
# We check for a flag file to avoid re-installing every time, or just pip install -q
if [ ! -f "$VENV_DIR/installed" ]; then
    echo "Installing wbdata, pandas, matplotlib, tabulate..."
    "$VENV_DIR/bin/python3" -m pip install -q wbdata pandas matplotlib tabulate requests
    touch "$VENV_DIR/installed"
fi

# Run the script
"$VENV_DIR/bin/python3" "$SCRIPT_NAME" "$@"

# deactivate
