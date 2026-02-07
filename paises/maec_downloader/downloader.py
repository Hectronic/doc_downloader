import requests
import argparse
import os
import sys
from urllib.parse import quote

def download_ficha_pais(country_name, output_dir):
    # Normalize country name for URL
    # Convention seems to be uppercase and spaces valid (encoded)
    # e.g. "MARRUECOS" -> "MARRUECOS_FICHA%20PAIS.pdf"
    # "COSTA RICA" -> "COSTA%20RICA_FICHA%20PAIS.pdf"
    
    country_upper = country_name.upper()
    
    # Handle specific manual overrides if common names differ from file names
    # For now, trust the user/standard input
    
    # Construct filename part
    # We obey the pattern: [NAME]_FICHA PAIS.pdf
    # But we need to URL encode the name part if it has spaces or accents
    # Actually, the example was ".../FichasPais/MARRUECOS_FICHA%20PAIS.pdf"
    # The space in "FICHA PAIS" is encoded.
    # The space in "COSTA RICA" would also be encoded.
    
    filename_base = f"{country_upper}_FICHA PAIS.pdf"
    # Encode for URL (spaces -> %20, etc)
    url_filename = quote(filename_base)
    
    base_url = "https://www.exteriores.gob.es/Documents/FichasPais/"
    full_url = f"{base_url}{url_filename}"
    
    print(f"Target URL: {full_url}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Referer': 'https://www.exteriores.gob.es/es/ServiciosAlCiudadano/Paginas/Fichas-pais.aspx'
    }
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    local_filename = f"{country_name.lower().replace(' ', '_')}_ficha_pais.pdf"
    local_path = os.path.join(output_dir, local_filename)
    
    try:
        response = requests.get(full_url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            with open(local_path, 'wb') as f:
                f.write(response.content)
            print(f"Successfully downloaded to: {local_path}")
            return True
        elif response.status_code == 403:
            print("Error 403: Access Forbidden.")
            print("Note: exteriors.gob.es often blocks cloud IPs/bots. Try running this from a residential network.")
            return False
        elif response.status_code == 404:
            print(f"Error 404: Document not found at {full_url}")
            print("Check the country name spelling (it must match the Spanish MAEC naming convention exactly).")
            return False
        else:
            print(f"Error {response.status_code}: {response.reason}")
            return False
            
    except Exception as e:
        print(f"Exception happened: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Download MAEC Ficha Pais PDF.")
    parser.add_argument('--term', required=True, help="Country name in Spanish (e.g. Marruecos, Francia)")
    parser.add_argument('--output', required=True, help="Absolute path to output directory")
    args = parser.parse_args()
    
    download_ficha_pais(args.term, args.output)

if __name__ == "__main__":
    main()
