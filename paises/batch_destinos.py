import subprocess
import os

# Mapping: {Input_Name: (English, Slug, Spanish_Corrected)}
COUNTRIES = {
    "Alemania": ("Germany", "germany", "Alemania"),
    "Tailandia": ("Thailand", "thailand", "Tailandia"),
    "Jordania": ("Jordan", "jordan", "Jordania"),
    "Eslovaquia": ("Slovakia", "slovakia", "Eslovaquia"),
    "Namibia": ("Namibia", "namibia", "Namibia"),
    "Hungría": ("Hungary", "hungary", "Hungría"),
    "Senegal": ("Senegal", "senegal", "Senegal"),
    "Costa de Marfil": ("Cote d'Ivoire", "cote-divoire", "Costa de Marfil"),
    "Nigeria": ("Nigeria", "nigeria", "Nigeria"),
    "Kazajistán": ("Kazakhstan", "kazakhstan", "Kazajistán"),
    "Pakistán": ("Pakistan", "pakistan", "Pakistán"),
    "Kenia": ("Kenya", "kenya", "Kenia"),
    "El Salvador": ("El Salvador", "el-salvador", "El Salvador"),
    "Brlguica": ("Belgium", "belgium", "Bélgica"), # Typo corrected
}

COLLECTION = "destinos"

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    orchestrator = os.path.join(base_dir, "get_full_dossier.py")

    for input_name, (en, slug, es) in COUNTRIES.items():
        print(f"\n🚀 Processing: {en} ({es})...")
        cmd = [
            "python3", orchestrator,
            "--country_en", en,
            "--country_slug", slug,
            "--country_es", es,
            "--collection", COLLECTION
            # Note: --summary is omitted by default to keep it fast, add if requested.
        ]
        
        try:
            subprocess.run(cmd, check=True)
            print(f"✅ Finished {en}")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed {en}: {e}")

if __name__ == "__main__":
    main()
