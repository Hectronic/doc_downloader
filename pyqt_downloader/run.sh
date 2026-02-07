#!/bin/bash

# Define virtual environment directory
VENV_DIR="venv"

# check if venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv $VENV_DIR
fi

# Activate venv
source $VENV_DIR/bin/activate

# Install requirements
if [ -f "requirements.txt" ]; then
    echo "Installing requirements..."
    pip install -r requirements.txt
else
    echo "requirements.txt not found!"
    exit 1
fi

# Check for wkhtmltopdf
if ! command -v wkhtmltopdf &> /dev/null; then
    echo "WARNING: wkhtmltopdf is not installed. PDF generation will likely fail."
    echo "Please install it using your package manager (e.g., sudo apt-get install wkhtmltopdf)."
fi

# Run the script
echo "Running pydoc_downloader.py..."
python pydoc_downloader.py
