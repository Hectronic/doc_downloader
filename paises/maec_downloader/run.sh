#!/bin/bash
# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# MAEC Ficha Pais Downloader Helper Script

VENV_DIR="venv"
SCRIPT_NAME="downloader.py"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}MAEC Ficha Pais Downloader Setup${NC}"

# Check if python3 is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 is not installed.${NC}"
    exit 1
fi

# Create virtual environment if it doesn't exist
# Create virtual environment if it doesn't exist or is invalid
if [ ! -f "$VENV_DIR/bin/pip" ]; then
    echo "Creating virtual environment..."
    rm -rf "$VENV_DIR"
    python3 -m venv "$VENV_DIR"
fi

# Install dependencies
if [ -f "requirements.txt" ]; then
    # echo "Checking requirements..."
    "$VENV_DIR/bin/python3" -m pip install -q -r requirements.txt
else
    # Install requests manually if requirements.txt missing
    echo "Installing requests..."
    "$VENV_DIR/bin/python3" -m pip install -q requests
fi

# Run the script
"$VENV_DIR/bin/python3" "$SCRIPT_NAME" "$@"

# deactivate
