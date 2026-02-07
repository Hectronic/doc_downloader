#!/bin/bash
# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

VENV_DIR="venv"
SCRIPT_NAME="downloader.py"

# Setup logic similar to others
if [ ! -d "$VENV_DIR" ]; then
    echo "Wikivoyage Downloader Setup"
    python3 -m venv "$VENV_DIR"
    "$VENV_DIR/bin/pip" install -q requests
fi

"$VENV_DIR/bin/python3" "$SCRIPT_NAME" "$@"
