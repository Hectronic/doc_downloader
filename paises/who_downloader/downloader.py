import argparse
import os
import requests
import json
import sys

def get_who_data(country_code_iso3):
    """Fetches key health indicators from WHO GHO OData API."""
    base_url = "https://ghoapi.azureedge.net/api"
    
    # Selected Indicators:
    # WHOSIS_000001: Life expectancy at birth (years)
    # MDG_0000000001: Infant mortality rate (per 1000 live births)
    # HWF_0001: Medical doctors (per 10 000 population)
    # FINPROTECTION_OOP_SHARE: Out-of-pocket expenditure as percentage of current health expenditure
    
    indicators = {
        "Life Expectancy (Both Sexes)": "WHOSIS_000001",
        "Infant Mortality Rate": "MDG_0000000001",
        "Medical Doctors (per 10k)": "HWF_0001"
    }

    results = {}

    for label, indicator_code in indicators.items():
        try:
            # We filter by SpatialDim (Country) and sort by TimeDim (Year) descending
            url = f"{base_url}/{indicator_code}"
            params = {
                "$filter": f"SpatialDim eq '{country_code_iso3}'",
                "$orderby": "TimeDim desc",
                "$top": 1 
            }
            
            r = requests.get(url, params=params)
            r.raise_for_status()
            data = r.json()
            
            if data["value"]:
                val = data["value"][0]
                numeric_val = val.get("NumericValue", "N/A")
                year = val.get("TimeDim", "N/A")
                results[label] = f"{numeric_val} ({year})"
            else:
                results[label] = "Data not available"
                
        except Exception as e:
            print(f"Error fetching {label}: {e}")
            results[label] = "Error"
            
    return results

def get_iso3_code(country_name):
    # Simple mapping or lookup would be better, but for now we rely on a small heuristic 
    # or an external library if available. Since we don't have pycountry installed by default,
    # we might need to rely on the orchestrator passing it, OR soft-fail.
    # For this task, let's try a simple manual match or a free API if possible.
    # Actually, World Bank search often exposes ISO3. 
    # Let's try to lookup via fuzzy matching on WHO country list endpoint if valuable, 
    # but for speed, let's assume standard ISO3.
    # We will assume the user passes a valid name, but WHO uses ISO3.
    # HACK: Let's use RestCountries to get the code quickly if we can, or just expect proper args.
    # Updated plan: The orchestrator uses 'country_slug' or 'country_en'. 
    # I will add a quick lookup helper using requests to RestCountries or similar if needed.
    # Let's just try to hit https://restcountries.com/v3.1/name/{name} to get the CCA3 code.
    try:
        r = requests.get(f"https://restcountries.com/v3.1/name/{country_name}")
        if r.status_code == 200:
            data = r.json()
            return data[0]["cca3"]
    except:
        pass
    
    # Fallback to common ones if simple names
    common = {
        "France": "FRA", "Spain": "ESP", "Italy": "ITA", "Egypt": "EGY", 
        "United States": "USA", "United Kingdom": "GBR", "Germany": "DEU"
    }
    return common.get(country_name, None)

def main():
    parser = argparse.ArgumentParser(description="Download WHO Health Data.")
    parser.add_argument('--term', required=True, help="Country Name")
    parser.add_argument('--output', required=True, help="Output directory")
    args = parser.parse_args()
    
    if not os.path.exists(args.output):
        os.makedirs(args.output)
        
    print(f"Resolving ISO3 code for {args.term}...")
    iso3 = get_iso3_code(args.term)
    
    if not iso3:
        print(f"Could not resolve ISO3 code for {args.term}. WHO data requires ISO3.")
        # Try one more fuzzy match?
        # Let's just create an empty file with a note to avoid breaking the pipeline
        with open(os.path.join(args.output, f"{args.term.lower()}_who_health.md"), 'w') as f:
            f.write("# WHO Health Data\n\nError: Could not resolve ISO3 code for country.")
        sys.exit(0)
        
    print(f"Fetching WHO data for {iso3}...")
    data = get_who_data(iso3)
    
    md_content = f"# WHO Health Statistics: {args.term}\n\n"
    md_content += f"*Source: World Health Organization (GHO)*\n\n"
    md_content += "| Indicator | Value | Year |\n"
    md_content += "| :--- | :--- | :--- |\n"
    
    for label, val_str in data.items():
        # Parsing "Value (Year)"
        if "(" in val_str:
            val, year = val_str.rsplit(" (", 1)
            year = year.rstrip(")")
        else:
            val = val_str
            year = "-"
        md_content += f"| {label} | {val} | {year} |\n"
        
    md_content += "\n"
    
    slug = args.term.lower().replace(" ", "_")
    filename = f"{slug}_who_health.md"
    filepath = os.path.join(args.output, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(md_content)
    print(f"WHO data saved to {filepath}")

if __name__ == "__main__":
    main()
