import wikipedia
import argparse
import os
import sys

def download_wikipedia_content(country_name, output_dir):
    # Set language to English (default)
    wikipedia.set_lang("en")
    
    print(f"Searching Wikipedia for: {country_name}...")
    
    try:
        # Search for the page
        search_results = wikipedia.search(country_name)
        if not search_results:
            print(f"No results found for {country_name}")
            return False
            
        # Assume the first result is the best match (usually true for countries)
        page_title = search_results[0]
        print(f"Found page: {page_title}")
        
        # Get the page object
        # auto_suggest=False prevents it from redirecting unexpectedly if not sure
        page = wikipedia.page(page_title, auto_suggest=False)
        
        # Sections to extract
        # Note: Wikipedia API doesn't give structured sections easily via the basic library.
        # We get the full content and might need to parse it or just dump it.
        # However, getting full content is often too much.
        # The 'wikipedia' library .content property gives the whole text.
        
        content = page.content
        
        # Let's try to be smart and extract specific sections if possible by finding headers.
        # Or just save the Summary + Full Content which contains all sections.
        # For a "dossier", specific sections are better, but parsing markdown from plain text is tricky.
        # We will save the Summary and the Full Content structure.
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        filename = f"{country_name.lower().replace(' ', '_')}_wikipedia.md"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# Wikipedia: {page.title}\n\n")
            f.write(f"**URL:** {page.url}\n\n")
            
            f.write("## Summary\n\n")
            f.write(page.summary)
            f.write("\n\n")
            
            f.write("## Full Content\n\n")
            f.write("*Note: The following is an extraction of the article text.*\n\n")
            
            # Simple formatting: Convert "== Header ==" style to Markdown
            formatted_content = content.replace("=== ", "#### ").replace("== ", "## ").replace(" ===", "").replace(" ==", "")
            f.write(formatted_content)
            
        print(f"Successfully saved to {filepath}")
        return True

    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation error: {e.options}")
        # Try to find a "Country" option
        for option in e.options:
            if "country" in option.lower():
                print(f"Retrying with: {option}")
                return download_wikipedia_content(option, output_dir)
        return False
        
    except wikipedia.exceptions.PageError:
        print(f"Page not found for {country_name}")
        return False
        
    except Exception as e:
        print(f"An error occurred: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Download Wikipedia content for a country.")
    parser.add_argument('--term', required=True, help="Country name (e.g. Spain, France)")
    parser.add_argument('--output', required=True, help="Absolute path to output directory")
    args = parser.parse_args()
    
    download_wikipedia_content(args.term, args.output)

if __name__ == "__main__":
    main()
