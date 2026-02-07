import os
import time
import requests
from bs4 import BeautifulSoup
import pdfkit
from urllib.parse import urljoin, urlparse

# Configuration
BASE_URL = "https://www.riverbankcomputing.com/static/Docs/PyQt6/index.html"
OUTPUT_DIR = "pyqt6_docs_pdfs"
WKHTMLTOPDF_PATH = "/usr/bin/wkhtmltopdf"  # Common path on Linux, adjust if needed

def get_soup(url):
    """Fetches a URL and returns a BeautifulSoup object."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.content, 'html.parser')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def save_as_pdf(url, output_path):
    """Converts a web page to PDF using pdfkit."""
    try:
        # Configure pdfkit to use wkhtmltopdf
        # We check if the binary exists, otherwise let pdfkit find it in PATH
        config = None
        if os.path.exists(WKHTMLTOPDF_PATH):
           config = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)
        
        # Options to improve PDF partial rendering if needed
        options = {
            'quiet': '',
            'enable-local-file-access': None,
            'disable-javascript': None, # Optional: might break some sites but usually faster for docs
            'no-stop-slow-scripts': None
        }

        pdfkit.from_url(url, output_path, configuration=config, options=options)
        print(f"Successfully saved: {output_path}")
    except Exception as e:
        print(f"Failed to convert {url} to PDF: {e}")

def main():
    # Create output directory
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created directory: {OUTPUT_DIR}")

    print(f"Fetching index from {BASE_URL}...")
    soup = get_soup(BASE_URL)
    if not soup:
        return

    # Find valid documentation links
    # PyQt docs usually have a list of Reference Guide links
    # We look for all links that are relative and unique.
    
    links_to_process = set()
    
    # Strategy: Find all links in the main content area (if identifiable) or just all local html links
    # For Riverbank docs, they seem to be flat or simple structure.
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        full_url = urljoin(BASE_URL, href)
        
        # Filter external links and non-html files
        if BASE_URL.rsplit('/', 1)[0] in full_url and full_url.endswith('.html'):
            # Avoid downloading the index itself if it's just a TOC, but sometimes it has content.
            # Let's include everything unique.
            # Remove anchors for deduplication
            clean_url = full_url.split('#')[0]
            links_to_process.add(clean_url)

    print(f"Found {len(links_to_process)} unique sections to download.")

    for i, url in enumerate(sorted(links_to_process)):
        # Determine filename
        filename = url.split('/')[-1].replace('.html', '.pdf')
        output_path = os.path.join(OUTPUT_DIR, filename)

        if os.path.exists(output_path):
            print(f"Skipping {filename} (already exists)")
            continue

        print(f"[{i+1}/{len(links_to_process)}] Processing {url}...")
        save_as_pdf(url, output_path)
        
        # Be polite
        time.sleep(1)

if __name__ == "__main__":
    main()
