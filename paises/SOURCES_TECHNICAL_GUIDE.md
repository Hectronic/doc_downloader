# Sources Technical Guide

This document defines the standard interface for all country data downloaders in this project. All services must adhere to this standard to ensure compatibility with the orchestrator.

## 1. Standard Interface

Each service is a self-contained directory with the following structure:

```
sources/
  [service_name]_downloader/
    downloader.py       # Main logic
    run.sh              # Execution wrapper
    requirements.txt    # Python dependencies (optional)
    venv/               # Virtual environment (auto-generated)
```

### 1.1 The `downloader.py` Script

The main Python script **MUST** accept the following arguments:

*   `--term`: The search term or identifier for the country (e.g., "Spain", "spain", "España").
*   `--output`: The **absolute path** to the output directory where files should be saved.

**Behavior:**
1.  Perform the download/scrape.
2.  Save all resulting files directly to `--output`. Do not create subdirectories unless strictly necessary for complex data structures.
3.  Do not print massive debug info to stdout unless necessary.
4.  Exit with code `0` on success, non-zero on failure.

**Template:**
```python
import argparse
import os

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--term', required=True, help="Country identifier")
    parser.add_argument('--output', required=True, help="Output directory path")
    args = parser.parse_args()
    
    # Ensure output exists (optional, orchestrator usually does it)
    if not os.path.exists(args.output):
        os.makedirs(args.output)
        
    # Logic...
    result_data = "..."
    
    # Save
    with open(os.path.join(args.output, "filename.md"), 'w') as f:
        f.write(result_data)

if __name__ == "__main__":
    main()
```

### 1.2 The `run.sh` Wrapper

The shell script acts as a standardized entry point that handles environment details (virtualenv, dependencies).

**Requirements:**
1.  Check/Install dependencies (`pip install ...`).
2.  Use a local `venv`.
3.  Forward **all** arguments (`$@`) to the python script.

**Standard Template:**
```bash
#!/bin/bash
VENV_DIR="venv"
SCRIPT_NAME="downloader.py"

# Setup Venv and Install Deps...
# (See existing scripts for boilerplate)

# Run
"$VENV_DIR/bin/python3" "$SCRIPT_NAME" "$@"
```

## 5. Wikivoyage
*   **Source**: Wikivoyage (MediaWiki API).
*   **Data**: Practical travel guide (transport, food, accommodation, customs).
*   **Method**: `requests` to `https://en.wikivoyage.org/w/api.php` with `action=query` and `explaintext=1`.
*   **Output**: `[slug]_wikivoyage.md`.
*   **Key Technical Detail**: Requires a valid `User-Agent` header to avoid 403 errors from Wikimedia.

### 6. Local LLM Summarizer (Optional)
*   **Source**: Local `.md` files in the output directory.
*   **Method**: `gpt4all` (Local LLM).
*   **Strategy**: Iterative Refinement.
    *   Loops through sorted files (Factbook -> Wiki -> Stats -> Reports).
    *   Refines a running "Current Dossier" by integrating new facts from each document.
*   **Output**: `executive_summary.md`.
*   **Trigger**: Use `--summary` flag in orchestrator.

## 2. Orchestrator Integration

The orchestrator (`get_full_dossier.py`) generates the output directory and simply calls each service's `run.sh` with the appropriate arguments.

```python
run_command(["./run.sh", "--term", TERM_VALUE, "--output", OUTPUT_DIR], cwd=SERVICE_DIR)
```

No file moving or cleanup logic is required in the orchestrator. The service is responsible for placing files in the correct location.
