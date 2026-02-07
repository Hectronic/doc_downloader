import os
import subprocess
import argparse
import sys

def run_command(command, cwd):
    """Runs a shell command in a specific directory."""
    try:
        # We use subprocess.call or run. check=True raises exception on failure
        print(f"Executing: {' '.join(command)} in {cwd}")
        subprocess.run(command, cwd=cwd, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Fetch full country dossier from all sources.")
    parser.add_argument('--country_en', required=True, help="Country name in English (e.g. 'Spain') - For World Bank, Wikipedia & Summarizer")
    parser.add_argument('--country_slug', required=True, help="Country slug (e.g. 'spain') - For CIA Factbook")
    parser.add_argument('--country_es', required=True, help="Country name in Spanish (e.g. 'España') - For MAEC")
    parser.add_argument('--collection', help="Optional collection name to group countries (e.g. 'EU', 'Latam')")
    parser.add_argument('--summary', action='store_true', help="Generate AI Executive Summary (requires gpt4all)")
    
    args = parser.parse_args()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    if args.collection:
        # If collection is provided, nest it: output/{Collection}/{Country}
        output_dir = os.path.join(base_dir, "output", args.collection, args.country_en)
    else:
        # Default behavior: output/{Country}
        output_dir = os.path.join(base_dir, "output", args.country_en)
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print(f"=== Generating Full Dossier for {args.country_en} ===")
    print(f"Output Directory: {output_dir}\n")
    
    # 1. CIA World Factbook
    print("--- 1. CIA World Factbook ---")
    cia_dir = os.path.join(base_dir, "cia_factbook_downloader")
    run_command(["./run.sh", "--term", args.country_slug, "--output", output_dir], cwd=cia_dir)
    print("\n")

    # 2. MAEC Ficha Pais
    print("--- 2. MAEC Ficha Pais ---")
    maec_dir = os.path.join(base_dir, "maec_downloader")
    run_command(["./run.sh", "--term", args.country_es, "--output", output_dir], cwd=maec_dir)
    print("\n")

    # 3. World Bank
    print("--- 3. World Bank Data ---")
    wb_dir = os.path.join(base_dir, "world_bank_downloader")
    run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=wb_dir)
    print("\n")

    # 4. Wikipedia
    print("--- 4. Wikipedia ---")
    wiki_dir = os.path.join(base_dir, "wikipedia_downloader")
    run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=wiki_dir)
    print("\n")

    # 5. Wikivoyage
    print("--- 5. Wikivoyage (Travel Guide) ---")
    voyage_dir = os.path.join(base_dir, "wikivoyage_downloader")
    run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=voyage_dir)
    print("\n")

    # 6. ReliefWeb (Safety/Crisis)
    print("--- 6. ReliefWeb (Situation Reports) ---")
    rw_dir = os.path.join(base_dir, "reliefweb_downloader")
    run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=rw_dir)
    print("\n")

    # 7. WHO (Health Stats)
    print("--- 7. WHO (Health Statistics) ---")
    who_dir = os.path.join(base_dir, "who_downloader")
    run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=who_dir)
    print("\n")

    # 8. Official Info (Social Media & Web)
    print("--- 8. Official Info (Websites & Social Media) ---")
    official_dir = os.path.join(base_dir, "official_info_downloader")
    run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=official_dir)
    print("\n")

    # 9. Media (Newspapers & News Outlets)
    print("--- 9. Media (Newspapers & News Outlets) ---")
    media_dir = os.path.join(base_dir, "media_downloader")
    run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=media_dir)
    print("\n")

    # 10. Local LLM Summarizer (Optional)
    if args.summary:
        print("--- 10. AI Executive Summary (Local LLM) ---")
        sum_dir = os.path.join(base_dir, "summarizer_service")
        run_command(["./run.sh", "--term", args.country_en, "--output", output_dir], cwd=sum_dir)
        print("\n")
    
    print(f"=== Dossier Complete ===")
    print(f"Files gathered in: {output_dir}")
    # List files logic
    if os.path.exists(output_dir):
        for f in os.listdir(output_dir):
            if not f.startswith("."):
                print(f" - {f}")

if __name__ == "__main__":
    main()
