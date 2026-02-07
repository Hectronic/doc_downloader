# Adding New Data Services

This guide explains how to add a new scraper or data source to the system using the unified standard interface.

## 1. Directory Structure
Create a new folder in `sources/` with the naming convention `[service_name]_downloader`.

```bash
mkdir sources/my_new_service_downloader
```

## 2. Implementation

### Step 1: Create `downloader.py`
Copy the standard template (see `SOURCES_TECHNICAL_GUIDE.md`) into your folder.
Implement the logic to fetch data using `args.term` and save files to `args.output`.

### Step 2: Create `run.sh`
Copy `run.sh` from any existing service (e.g., `wikipedia_downloader/run.sh`).
Update dependency installation steps if needed.
Ensure it calls `downloader.py "$@"`.

### Step 3: Requirements
Create `requirements.txt` if you have external dependencies.

## 3. Integration

To make your service part of the master dossier:

1.  Open `sources/get_full_dossier.py`.
2.  Determine which argument matches your service input (English name, Slug, Spanish name, etc).
3.  Add a block to call your service:

```python
# 5. My New Service
print("--- 5. My New Service ---")
service_dir = os.path.join(base_dir, "my_new_service_downloader")
run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=service_dir)
print("\n")
```

That's it! The orchestrator handles directory creation and the service handles file placement.
