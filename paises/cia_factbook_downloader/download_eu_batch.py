import time
import os
from get_country_info import scrape_country_data_json, get_country_slug

eu_countries = [
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", 
    "Czechia", "Denmark", "Estonia", "Finland", "France", 
    "Germany", "Greece", "Hungary", "Ireland", "Italy", 
    "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", 
    "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", 
    "Spain", "Sweden"
]

# Note: "Czechia" is the short form used by CIA usually, or "Czech Republic". 
# "Cyprus" might just be "Cyprus".
# We should verification print first or just try to run.

def main():
    print(f"Starting batch download for {len(eu_countries)} EU countries...")
    
    for country in eu_countries:
        print(f"\nProcessing: {country}")
        try:
            md_output = scrape_country_data_json(country)
            if md_output:
                slug = get_country_slug(country)
                output_dir = "UE"
                # Ensure directory exists just in case
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
                    
                filename = os.path.join(output_dir, f"{slug}_factbook_complete.md")
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(md_output)
                print(f"  -> Saved to {filename}")
            else:
                print(f"  -> Failed to download content for {country}")
            
            # Be polite to the server
            time.sleep(1) 
            
        except Exception as e:
            print(f"  -> Error processing {country}: {e}")

    print("\nBatch download complete.")

if __name__ == "__main__":
    main()
