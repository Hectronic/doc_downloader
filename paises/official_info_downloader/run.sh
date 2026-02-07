#!/bin/bash
# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# Official Info Downloader Helper Script

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

VENV_DIR="venv"
SCRIPT_NAME="downloader.py"

# Colors
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${GREEN}Official Info Downloader Setup${NC}"

# Check python
if ! command -v python3 &> /dev/null; then
    echo "python3 could not be found"
    exit 1
fi

# Setup Venv
if [ ! -f "$VENV_DIR/bin/pip" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR" --clear
fi

# Activate
source "$VENV_DIR/bin/activate"

# Install Dependencies
if [ -f "requirements.txt" ]; then
    "$VENV_DIR/bin/python3" -m pip install -q -r requirements.txt
fi

# Run
echo "Fetching Official Info (Websites & Social Media)..."
"$VENV_DIR/bin/python3" "$SCRIPT_NAME" "$@"
