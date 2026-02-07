import argparse
import requests
import os
import sys
from bs4 import BeautifulSoup
import re

def scrape_official_info(country_name, output_dir):
    # Search for the country page on Wikipedia
    search_url = f"https://en.wikipedia.org/wiki/{country_name.replace(' ', '_')}"
    print(f"Fetching Wikipedia page: {search_url}")
    
    headers = {
        'User-Agent': 'OfficialInfoScraper/1.0 (contact: your-email@example.com) doc_downloader project'
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"Error: Could not find Wikipedia page for {country_name}")
            return False
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        info = {
            "Official Website": None,
            "Social Media": []
        }
        
        # 1. Look in the Infobox for "Official website"
        infobox = soup.find('table', class_='infobox')
        if infobox:
            # Look for any row that contains "website"
            for row in infobox.find_all(['tr', 'th', 'td']):
                row_text = row.get_text()
                if re.search(r'Official website|Website', row_text, re.I):
                    link = row.find('a', href=True)
                    if link:
                        href = str(link['href'])
                        if not href.startswith(('#', '/wiki/')):
                            info["Official Website"] = href
                            break
            
            # Secondary check: Look for any link with .gov or .gob or .org in the infobox if nothing found
            if not info["Official Website"]:
                 for link in infobox.find_all('a', href=True):
                     href = str(link['href'])
                     if re.search(r'\.gov|\.gob|\.int', href) and not href.startswith(('#', '/wiki/')):
                         info["Official Website"] = href
                         break

        # 2. Look in "External links" section for Social Media
        # Common patterns in external links
        social_patterns = {
            "Twitter/X": r'twitter\.com|x\.com',
            "Facebook": r'facebook\.com',
            "Instagram": r'instagram\.com',
            "YouTube": r'youtube\.com',
            "Telegram": r't\.me',
            "LinkedIn": r'linkedin\.com'
        }
        
        # Find all external links
        external_links_section = soup.find('span', id='External_links')
        if external_links_section:
            # Look at the list items following this span
            parent = external_links_section.find_parent(['h2', 'h3'])
            if parent:
                next_node = parent.find_next_sibling()
                while next_node and next_node.name not in ['h2', 'h3']:
                    if next_node.name in ['ul', 'ol']:
                        links = next_node.find_all('a', href=True)
                        for l in links:
                            href = str(l['href'])
                            text = l.get_text()
                            for platform, pattern in social_patterns.items():
                                if re.search(pattern, href):
                                    info["Social Media"].append({
                                        "Platform": platform,
                                        "URL": href,
                                        "Label": text.strip()
                                    })
                    next_node = next_node.find_next_sibling()

        # 3. Fallback: Search all links for social media if none found in External links
        if not info["Social Media"]:
            all_links = soup.find_all('a', href=True)
            for l in all_links:
                href = str(l['href'])
                for platform, pattern in social_patterns.items():
                    if re.search(pattern, href) and "wikipedia.org" not in href:
                        # Avoid duplicates
                        if not any(s["URL"] == href for s in info["Social Media"]):
                            info["Social Media"].append({
                                "Platform": platform,
                                "URL": href,
                                "Label": platform
                            })

        # Save results to Markdown
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        filename = f"{country_name.lower().replace(' ', '_')}_official_info.md"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# Official Information: {country_name}\n\n")
            f.write(f"Source: {search_url}\n\n")
            
            f.write("## Official Website\n\n")
            if info["Official Website"]:
                f.write(f"- [{info['Official Website']}]({info['Official Website']})\n")
            else:
                f.write("- Not found in Wikipedia infobox.\n")
            f.write("\n")
            
            f.write("## Social Media Accounts\n\n")
            if info["Social Media"]:
                for s in info["Social Media"]:
                    f.write(f"- **{s['Platform']}**: [{s['Label']}]({s['URL']})\n")
            else:
                f.write("- No official social media accounts found in Wikipedia external links.\n")
                
        print(f"Official info saved to {filepath}")
        return True
        
    except Exception as e:
        print(f"An error occurred: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Scrape official info and social media for a country.")
    parser.add_argument('--term', required=True, help="Country name (e.g. Spain, France)")
    parser.add_argument('--output', required=True, help="Absolute path to output directory")
    args = parser.parse_args()
    
    scrape_official_info(args.term, args.output)

if __name__ == "__main__":
    main()
