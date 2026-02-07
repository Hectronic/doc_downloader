#!/bin/bash

# Define virtual environment directory
VENV_DIR="venv"

# check if venv exists
# check if venv exists and is valid
if [ ! -f "$VENV_DIR/bin/pip" ]; then
    echo "Creating virtual environment..."
    python3 -m venv $VENV_DIR --clear
fi

# Install requirements
echo "Installing/Checking requirements..."
"$VENV_DIR/bin/python3" -m pip install requests beautifulsoup4

# Run the script
# Accepts all arguments passed to run.sh (should be --term X --output Y)
"$VENV_DIR/bin/python3" downloader.py "$@"
