# Data Sources

This directory contains the individual scrapers/downloaders for different data sources. Each folder represents a self-contained service.

## Available Services

### 1. `cia_factbook_downloader`
*   **Source**: CIA World Factbook (USA).
*   **Content**: Geography, Politics, Economy, Demographics, Military, Transnational Issues.
*   **Format**: Markdown dossier (`{slug}_factbook_complete.md`).
*   **Input**: Country slug (kebab-case, e.g., `united-kingdom`).

### 2. `maec_downloader`
*   **Source**: Ministerio de Asuntos Exteriores, Unión Europea y Cooperación (Spain).
*   **Content**: "Ficha País" (PDF). General overview and diplomatic relations.
*   **Format**: PDF Document (`{country}_ficha_pais.pdf`).
*   **Input**: Country name in Spanish (e.g., `Reino Unido`).

### 3. `world_bank_downloader`
*   **Wikipedia**: Narrative history, geography, and politics.
*   **Wikivoyage**: Practical travel guide (Get in, Eat, Sleep, Local customs).
*   **World Bank**: Economic indicators (GDP, Inflation) with generated charts.Social, Education, and Environment categories.
*   **Format**: Markdown report (`{country}_wb_data.md`) and Plots (`{country}_economy.png`).
*   **Input**: Country name in English (standard Name or potentially ISO code).

### 4. `wikipedia_downloader`
*   **Source**: Wikipedia (English).
*   **Content**: Narrative Summary, History, Geography, Demographics, Culture.
*   **Format**: Markdown (`{slug}_wikipedia.md`).
*   **Input**: Country name in English.

## Usage

## Usage
You can run each downloader individually using their `run.sh` script, or use the master orchestrator `get_full_dossier.py` in this directory.

### Orchestrator Arguments
*   `--country_en`: English Name (World Bank, Wikipedia).
*   `--country_slug`: Slug (CIA).
*   `--country_es`: Spanish Name (MAEC).
*   `--collection`: (Optional) Folder name to group countries (e.g. `EU`, `Neighbors`).
*   `--summary`: (Optional) Generate AI Executive Summary (requires gpt4all).

### Example
```bash
python3 get_full_dossier.py --country_en France --country_slug france --country_es Francia --collection Europe2024 --summary
```
Output: `sources/output/Europe2024/France/`
