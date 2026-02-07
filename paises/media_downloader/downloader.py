import argparse
import requests
import os
import sys
from bs4 import BeautifulSoup
import re

def get_media_info(country_name, output_dir):
    # Potential Wikipedia page titles
    targets = [
        f"List of newspapers in {country_name}",
        f"Media of {country_name}",
        f"Mass media in {country_name}"
    ]
    
    headers = {
        'User-Agent': 'MediaInfoScraper/1.0 (contact: your-email@example.com) doc_downloader project'
    }
    
    found_content = False
    all_media = []
    source_url = ""

    for target in targets:
        search_url = f"https://en.wikipedia.org/wiki/{target.replace(' ', '_')}"
        print(f"Trying: {search_url}")
        
        try:
            response = requests.get(search_url, headers=headers, timeout=15)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                source_url = search_url
                
                # Look for lists or tables of newspapers
                content_div = soup.find('div', class_='mw-parser-output')
                if not content_div:
                    content_div = soup.find('div', id='mw-content-text')
                
                if content_div:
                    current_section = None
                    section_media = []
                    
                    keywords = ['newspaper', 'daily', 'national', 'regional', 'press', 'online', 'media', 'weekly', 'monthly', 'news']
                    
                    # Get all relevant tags in document order
                    for child in content_div.find_all(['h2', 'h3', 'h4', 'ul', 'ol', 'table']):
                        if child.name in ['h2', 'h3', 'h4']:
                            # Save previous section if it had content
                            if current_section and section_media:
                                all_media.append({"section": current_section, "items": section_media})
                                found_content = True
                            
                            header_text = child.get_text().lower()
                            if any(kw in header_text for kw in keywords):
                                current_section = child.get_text().replace('[edit]', '').strip()
                                section_media = []
                            else:
                                current_section = None # Not a media section
                        
                        elif current_section:
                            # Process lists
                            if child.name in ['ul', 'ol']:
                                # Avoid nested lists if we are already processing them?
                                # Actually find_all will give us nested ones too.
                                # Let's only take top-level li for this child.
                                for li in child.find_all('li', recursive=False):
                                    a = li.find('a', href=True)
                                    if a:
                                        href = str(a['href'])
                                        if not href.startswith(('#', '/wiki/Category:', '/wiki/File:')):
                                            name = li.get_text().strip()
                                            full_url = "https://en.wikipedia.org" + href if href.startswith('/wiki/') else href
                                            section_media.append({"name": name, "url": full_url})
                            
                            # Process tables
                            elif child.name == 'table':
                                for tr in child.find_all('tr'):
                                    tds = tr.find_all(['td', 'th'])
                                    if tds:
                                        a = tds[0].find('a', href=True)
                                        if a:
                                            href = str(a['href'])
                                            if not href.startswith(('#', '/wiki/Category:', '/wiki/File:')):
                                                name = tds[0].get_text().strip()
                                                if len(name) > 2:
                                                    full_url = "https://en.wikipedia.org" + href if href.startswith('/wiki/') else href
                                                    section_media.append({"name": name, "url": full_url})
                    
                    # Last section
                    if current_section and section_media:
                        all_media.append({"section": current_section, "items": section_media})
                        found_content = True



                
                if found_content:
                    break # Stop if we found good data
        except Exception as e:
            print(f"Error checking {target}: {e}")

    # Fallback: if no specific list found, try the main country page "Media" section
    if not found_content:
        search_url = f"https://en.wikipedia.org/wiki/{country_name.replace(' ', '_')}"
        print(f"Fallback to main page: {search_url}")
        try:
            response = requests.get(search_url, headers=headers, timeout=15)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                media_header = soup.find('span', id=re.compile(r'Media', re.I))
                if not media_header:
                    media_header = soup.find(string=re.compile(r'Media', re.I))
                
                if media_header:
                    source_url = search_url
                    parent = media_header.find_parent(['h2', 'h3'])
                    if parent:
                        next_node = parent.find_next_sibling()
                        media_in_section = []
                        while next_node and next_node.name not in ['h2', 'h3']:
                            # Just collect all links in this section as "General Media"
                            links = next_node.find_all('a', href=True)
                            for l in links:
                                href = str(l['href'])
                                if not href.startswith(('#', '/wiki/Category:', '/wiki/File:')):
                                    name = l.get_text().strip()
                                    if len(name) > 2:
                                        full_url = "https://en.wikipedia.org" + href if href.startswith('/wiki/') else href
                                        media_in_section.append({"name": name, "url": full_url})
                            next_node = next_node.find_next_sibling()
                        
                        if media_in_section:
                            all_media.append({"section": "Media (General)", "items": media_in_section})
                            found_content = True
        except Exception as e:
            print(f"Fallback error: {e}")

    # Save results
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    filename = f"{country_name.lower().replace(' ', '_')}_media.md"
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"# Media and Newspapers: {country_name}\n\n")
        if source_url:
            f.write(f"Source: {source_url}\n\n")
        
        if all_media:
            for section in all_media:
                f.write(f"## {section['section']}\n\n")
                # Remove duplicates in section
                seen = set()
                for item in section['items']:
                    if item['name'] not in seen and len(item['name']) > 2:
                        f.write(f"- [{item['name']}]({item['url']})\n")
                        seen.add(item['name'])
                f.write("\n")
        else:
            f.write("No specific media list found.\n")
            
    print(f"Media info saved to {filepath}")
    return True

def main():
    parser = argparse.ArgumentParser(description="Scrape main media and newspapers for a country.")
    parser.add_argument('--term', required=True, help="Country name (e.g. Spain, France)")
    parser.add_argument('--output', required=True, help="Absolute path to output directory")
    args = parser.parse_args()
    
    get_media_info(args.term, args.output)

if __name__ == "__main__":
    main()
