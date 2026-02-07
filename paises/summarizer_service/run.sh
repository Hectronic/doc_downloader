#!/bin/bash
# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# Summarizer Service Helper Script

VENV_DIR="venv"
SCRIPT_NAME="downloader.py"

# Colors
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${GREEN}Summarizer Service Setup${NC}"

# Check python
if ! command -v python3 &> /dev/null; then
    echo "python3 could not be found"
    exit 1
fi

# Setup Venv
if [ ! -f "$VENV_DIR/bin/pip" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR" --clear
    "$VENV_DIR/bin/python3" -m pip install --upgrade pip
fi

# Install Dependencies
# gpt4all can be tricky, ensure we check
if [ -f "requirements.txt" ]; then
    # Helper to check if gpt4all is installed
    if ! "$VENV_DIR/bin/python3" -c "import gpt4all" &> /dev/null; then
         echo "Installing dependencies (this might take a moment)..."
         "$VENV_DIR/bin/python3" -m pip install -r requirements.txt
    fi
fi

# Run
echo "Running Summarizer..."
"$VENV_DIR/bin/python3" "$SCRIPT_NAME" "$@"
