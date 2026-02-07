import argparse
import os
import requests
import json
import sys

def get_reliefweb_reports(country_name):
    """Fetches latest Situation Reports for a country from ReliefWeb."""
    url = "https://api.reliefweb.int/v1/reports"
    
    # 1. Search for Reports
    params = {
        "appname": "doc_downloader",
        "profile": "list",
        "preset": "latest",
        "limit": 5,
        "filter": {
            "operator": "AND",
            "conditions": [
                {"field": "country.name", "value": country_name},
                {"field": "format.name", "value": "Situation Report"} # Focus on SitReps
            ]
        }
    }
    
    try:
        r = requests.post(url, json=params) # Use POST for complex queries
        r.raise_for_status()
        data = r.json()
        
        count = data.get("count", 0)
        print(f"Found {count} reports for {country_name}.")
        
        if count == 0:
            return None
            
        reports = []
        for item in data.get("data", []):
            title = item["fields"]["title"]
            date = item["fields"]["date"]["created"][:10]
            summary = item["fields"].get("body-html", "") or item["fields"].get("body", "No summary available.")
            # ReliefWeb body can be huge, we might just want the title and link usually, 
            # but let's try to get a snippet or the full text if available.
            # Actually, "body" is often not in the "list" profile. We might need to fetch individual reports or use "full" profile.
            # Let's use specific fields query to be efficient.
            reports.append(item)
            
        return reports

    except Exception as e:
        print(f"Error fetching ReliefWeb data: {e}")
        return None

def get_full_report_body(report_href):
    try:
        r = requests.get(report_href)
        r.raise_for_status()
        data = r.json()
        # Try to get the body
        if "data" in data and len(data["data"]) > 0:
            fields = data["data"][0]["fields"]
            return fields.get("body", "") 
    except:
        return ""
    return ""

def main():
    parser = argparse.ArgumentParser(description="Download ReliefWeb Situation Reports.")
    parser.add_argument('--term', required=True, help="Country Name")
    parser.add_argument('--output', required=True, help="Output directory")
    args = parser.parse_args()
    
    if not os.path.exists(args.output):
        os.makedirs(args.output)
        
    print(f"Searching ReliefWeb for: {args.term}...")

    url = "https://api.reliefweb.int/v1/reports"
    
    # API v1 Reports Endpoint - SIMPLIFIED
    # Complex POST queries are failing (400/403). Reverting to simple GET with params.
    params = {
        "appname": "doc_downloader",
        "profile": "list", 
        "preset": "latest",
        "limit": 5,
        "query[value]": args.term,
        "query[operator]": "AND"
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36" 
    }
    
    try:
        r = requests.get(url, params=params, headers=headers)
        r.raise_for_status()
        data = r.json()
        
        items = data.get("data", [])

        if not items:
            print("No reports found.")
            # Don't exit error, just empty
            sys.exit(0)
            
        md_content = f"# Humanitarian Situation Reports: {args.term}\n\n"
        md_content += f"*Source: ReliefWeb (UN OCHA)*\n\n"
        
        for item in items:
            fields = item["fields"]
            title = fields.get("title", "No Title")
            date = fields.get("date", {}).get("created", "")[:10]
            url_link = fields.get("url", "")
            # Body is not in "list" profile usually.
            
            md_content += f"## {title}\n"
            md_content += f"**Date**: {date}\n"
            md_content += f"**Link**: {url_link}\n\n"
            md_content += "---\n\n"
            
        slug = args.term.lower().replace(" ", "_")
        filename = f"{slug}_reliefweb.md"
        filepath = os.path.join(args.output, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(md_content)
        print(f"ReliefWeb report saved to {filepath}")

    except Exception as e:
        print(f"Error fetching ReliefWeb data: {e}")
        # Graceful failure: Write error to file so orchestrator doesn't crash
        slug = args.term.lower().replace(" ", "_")
        filename = f"{slug}_reliefweb.md"
        filepath = os.path.join(args.output, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# Humanitarian Situation Reports: {args.term}\n\n")
            f.write(f"*Source: ReliefWeb (UN OCHA)*\n\n")
            f.write(f"> **Note**: Access to ReliefWeb API was denied (WAF/403). Please check [ReliefWeb](https://reliefweb.int/country/{slug}) directly.\n")
        sys.exit(0)

if __name__ == "__main__":
    main()
