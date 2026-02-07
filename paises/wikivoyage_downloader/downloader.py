import argparse
import os
import requests
import sys
import json
import re

def get_wikivoyage_content(country_name):
    """Fetches full content from Wikivoyage via MediaWiki API."""
    url = "https://en.wikivoyage.org/w/api.php"
    
    # First search to get the correct title (handling case sensitivity etc)
    search_params = {
        "action": "opensearch",
        "search": country_name,
        "limit": 1,
        "namespace": 0,
        "format": "json"
    }

    headers = {
        "User-Agent": "DocDownloaderBot/1.0 (hector@example.com)" 
    }
    
    try:
        r = requests.get(url, params=search_params, headers=headers)
        r.raise_for_status()
        data = r.json()
        
        if not data[1]:
            print(f"No result found for {country_name}")
            return None
            
        title = data[1][0]
        print(f"Found page: {title}")
        
        # Now fetch content
        content_params = {
            "action": "query",
            "prop": "extracts",
            "titles": title,
            "explaintext": 1, # Get plain text
            "format": "json",
            "redirects": 1
        }
        
        r = requests.get(url, params=content_params, headers=headers)
        r.raise_for_status()
        data = r.json()
        
        pages = data["query"]["pages"]
        # pages is a dict with pageid as keys. We just want the first one.
        for page_id, page_data in pages.items():
            if page_id == "-1":
                return None
            return page_data.get("extract", "")
            
    except Exception as e:
        print(f"Error fetching Wikivoyage data: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Download Wikivoyage Travel Guide.")
    parser.add_argument('--term', required=True, help="Country Name")
    parser.add_argument('--output', required=True, help="Output directory")
    args = parser.parse_args()
    
    if not os.path.exists(args.output):
        os.makedirs(args.output)
        
    print(f"Searching Wikivoyage for: {args.term}...")
    content = get_wikivoyage_content(args.term)
    
    if content:
        # Simple cleanup - maybe add a header
        md_content = f"# Wikivoyage Travel Guide: {args.term}\n\n"
        md_content += f"*Source: Wikivoyage (Creative Commons Attribution-ShareAlike)*\n\n"
        md_content += content
        
        slug = args.term.lower().replace(" ", "_")
        filename = f"{slug}_wikivoyage.md"
        filepath = os.path.join(args.output, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(md_content)
        print(f"Travel guide saved to {filepath}")
    else:
        print("Failed to download content.")
        sys.exit(1)

if __name__ == "__main__":
    main()
