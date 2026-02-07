import argparse
import requests
import argparse
import sys
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def get_country_slug(country_name):
    """Converts country name to CIA URL slug format (kebab-case)."""
    return country_name.lower().replace(' ', '-')

def clean_html_text(html_content):
    """Converts HTML content to clean text/markdown."""
    if not html_content:
        return ""
    soup = BeautifulSoup(html_content, 'html.parser')
    for br in soup.find_all("br"):
        br.replace_with("\n")
    return soup.get_text(separator='\n', strip=True)

def scrape_country_data_json(country_name):
    slug = get_country_slug(country_name)
    base_url = "https://www.cia.gov"
    json_url = f"https://www.cia.gov/the-world-factbook/page-data/countries/{slug}/page-data.json"
    human_url = f"https://www.cia.gov/the-world-factbook/countries/{slug}/"
    
    print(f"Fetching data from JSON: {json_url}")
    try:
        response = requests.get(json_url, timeout=15)
        if response.status_code == 404:
            print(f"Error: Data not found for country '{country_name}' (slug: {slug})")
            return None
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

    # Navigate to the core data structure
    try:
        result_data = data['result']['data']
    except KeyError:
        print("Error: JSON structure mismatch (missing result.data)")
        return None

    md_output = f"# {country_name.title()} - CIA World Factbook Dossier\n\n"
    
    # --- Part 1: Main Data (Fields) ---
    md_output += "# Part 1: Main Data\n"
    md_output += f"Source: {human_url}\n\n"
    
    fields = result_data.get('fields', {}).get('nodes', [])
    if fields:
        # Sort fields alphabetically by name for consistent output
        fields.sort(key=lambda x: x.get('name', ''))
        
        for field in fields:
            name = field.get('name', 'Unknown Field')
            # Extract HTML data and clean it
            raw_data = field.get('data', '')
            clean_data = clean_html_text(raw_data)
            
            md_output += f"## {name}\n\n{clean_data}\n\n"
    else:
        md_output += "No main data fields found.\n\n"

    # --- Part 2: Travel Facts ---
    md_output += "\n---\n\n# Part 2: Travel Facts\n"
    md_output += f"Source: {human_url}travel-facts/\n\n"
    
    travel_fact_data = result_data.get('travelFact') or {}
    travel_facts = travel_fact_data.get('values', [])
    if travel_facts:
        for item in travel_facts:
            label = item.get('label', 'Unknown')
            raw_value = item.get('value', '')
            clean_value = clean_html_text(raw_value)
            
            md_output += f"## {label} (Travel)\n\n{clean_value}\n\n"
    else:
        md_output += "No travel facts available.\n\n"

    # --- Part 3: Images ---
    md_output += "\n---\n\n# Part 3: Images\n"
    md_output += f"Source: {human_url}images/\n\n"
    
    # Image path structure based on debug:
    # localFile -> childImageSharp -> gatsbyImageData -> images -> fallback -> src
    images = result_data.get('country', {}).get('images', [])
    if images:
        md_output += "## Photos\n\n"
        for img in images:
            caption = img.get('caption') or img.get('altText') or "Image"
            src = None
            try:
                src = img['localFile']['childImageSharp']['gatsbyImageData']['images']['fallback']['src']
            except (KeyError, TypeError):
                pass
            
            if src:
                full_src = urljoin(base_url, src)
                md_output += f"![{caption}]({full_src})\n\n"
    else:
        md_output += "No images available.\n\n"
        
    return md_output

    return md_output

def main():
    parser = argparse.ArgumentParser(description="Download CIA World Factbook data for a country.")
    parser.add_argument('--term', required=True, help="Country slug (kebab-case, e.g. 'spain')")
    parser.add_argument('--output', required=True, help="Absolute path to output directory")
    args = parser.parse_args()

    md_output = scrape_country_data_json(args.term)
    
    if md_output:
        import os
        if not os.path.exists(args.output):
            os.makedirs(args.output)
            
        filename = f"{get_country_slug(args.term)}_factbook_complete.md"
        filepath = os.path.join(args.output, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(md_output)
        print(f"Data saved to {filepath}")
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
