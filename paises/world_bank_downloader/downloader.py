import argparse
import wbdata
import datetime
import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

def download_wb_data(country_name, output_dir):
    print(f"Searching for country: {country_name}...")
    
    # 1. Search for country ISO code
    # wbdata.search_countries(country_name) prints to stdout, so we might need a better way
    # or just try to find it in the list.
    
    countries = wbdata.get_countries()
    country_code = None
    
    # Simple search (case insensitive)
    for c in countries:
        if c['name'].lower() == country_name.lower():
            country_code = c['id']
            print(f"Found country: {c['name']} ({country_code})")
            break
    
    if not country_code:
        # Try finding by partial match if exact match fails
        for c in countries:
            if country_name.lower() in c['name'].lower():
                country_code = c['id']
                print(f"Found country (partial match): {c['name']} ({country_code})")
                break
    
    if not country_code:
        print(f"Error: Could not find country '{country_name}' in World Bank database.")
        return

def download_wb_data(country_name, output_dir):
    print(f"Searching for country: {country_name}...")
    
    # 1. Search for country ISO code
    # wbdata.search_countries(country_name) prints to stdout, so we might need a better way
    # or just try to find it in the list.
    
    countries = wbdata.get_countries()
    country_code = None
    
    # Simple search (case insensitive)
    for c in countries:
        if c['name'].lower() == country_name.lower():
            country_code = c['id']
            print(f"Found country: {c['name']} ({country_code})")
            break
    
    if not country_code:
        # Try finding by partial match if exact match fails
        for c in countries:
            if country_name.lower() in c['name'].lower():
                country_code = c['id']
                print(f"Found country (partial match): {c['name']} ({country_code})")
                break
    
    if not country_code:
        print(f"Error: Could not find country '{country_name}' in World Bank database.")
        return

    # 2. Define Indicators
    # A more comprehensive list categorized
    # Note: Using date argument instead of data_date for newer wbdata
    
    indicators = {
        # Economy
        'NY.GDP.MKTP.CD': 'GDP (USD)',
        'NY.GDP.MKTP.KD.ZG': 'GDP Growth (%)',
        'NY.GNP.PCAP.CD': 'GNI per Capita (USD)',
        'FP.CPI.TOTL.ZG': 'Inflation (%)',
        'SL.UEM.TOTL.ZS': 'Unemployment (%)',
        # 'SI.POV.DDAY': 'Poverty (<$2.15/day) (%)',
        
        # Trade
        'NE.EXP.GNFS.ZS': 'Exports (% GDP)',
        'NE.IMP.GNFS.ZS': 'Imports (% GDP)',
        'BX.KLT.DINV.WD.GD.ZS': 'FDI Net Inflows (% GDP)',
        
        # Social / Demographics
        'SP.POP.TOTL': 'Population',
        'SP.DYN.LE00.IN': 'Life Expectancy',
        'SP.DYN.TFRT.IN': 'Fertility Rate',
        'SM.POP.NETM': 'Net Migration',
        
        # Education
        'SE.PRM.ENRR': 'School Enrollment, Primary (% gross)',
        'SE.SEC.ENRR': 'School Enrollment, Secondary (% gross)',
        
        # Environment / Energy
        # 'EN.ATM.CO2E.PC': 'CO2 Emissions (metric tons per capita)',
        # 'EG.USE.ELEC.KH.PC': 'Electric Power Cons. (kWh/capita)',
        'EG.FEC.RNEW.ZS': 'Renewable Energy Cons. (% total)',
        
        # Business - Doing Business project discontinued, removing potentially invalid indicators
        # 'IC.REG.DURS': 'Time to Start Business (days)'
    }

    print("Fetching data (last 20 years)...")
    # Date range
    data_date = (datetime.datetime.now() - datetime.timedelta(days=365*20), datetime.datetime.now())
    
    try:
        # Note: wbdata 1.0+ uses 'date' argument, older uses 'data_date'.
        # We try 'date' first as per previous error correction.
        df = wbdata.get_dataframe(indicators, country=country_code, date=data_date)
    except Exception as e:
        print(f"Error fetching data: {e}")
        return

    # Clean up dataframe
    df = df.sort_index(ascending=False) # Recent first
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 3. Generate Markdown Report
    output_filename = f"{country_name.lower().replace(' ', '_')}_wb_data.md"
    output_path = os.path.join(output_dir, output_filename)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"# World Bank Data: {country_name.title()}\n\n")
        f.write(f"**Country Code:** {country_code}\n")
        f.write(f"**Source:** [World Bank Open Data](https://data.worldbank.org/country/{country_code})\n\n")
        
        f.write("## Key Indicators (Last 5 Years)\n\n")
        # Format table for last 5 years
        stats_head = df.head(5).reset_index()
        # Convert date to string for better formatting if it's not
        stats_head['date'] = stats_head['date'].astype(str)
        
        # Format functions
        def format_currency(x):
            if pd.isna(x): return "N/A"
            if x >= 1e9: return f"${x/1e9:.2f} B"
            if x >= 1e6: return f"${x/1e6:.2f} M"
            return f"${x:,.2f}"

        def format_percent(x):
            if pd.isna(x): return "N/A"
            return f"{x:.2f}%"

        def format_number(x):
           if pd.isna(x): return "N/A"
           return f"{x:,.2f}"

        def format_int(x):
           if pd.isna(x): return "N/A"
           return f"{x:,.0f}"

        # Apply formatting safely (check if column exists first)
        if 'GDP (USD)' in stats_head: stats_head['GDP (USD)'] = stats_head['GDP (USD)'].apply(format_currency)
        if 'GNI per Capita (USD)' in stats_head: stats_head['GNI per Capita (USD)'] = stats_head['GNI per Capita (USD)'].apply(format_currency)
        if 'Population' in stats_head: stats_head['Population'] = stats_head['Population'].apply(format_int)
        
        # Percentages
        for col in ['GDP Growth (%)', 'Inflation (%)', 'Unemployment (%)', 'Poverty (<$2.15/day) (%)', 
                    'Exports (% GDP)', 'Imports (% GDP)', 'FDI Net Inflows (% GDP)', 'Renewable Energy Cons. (% total)']:
            if col in stats_head: stats_head[col] = stats_head[col].apply(format_percent)
            
        # Numbers
        for col in ['Life Expectancy', 'Fertility Rate', 'CO2 Emissions (metric tons per capita)', 'Time to Start Business (days)']:
            if col in stats_head: stats_head[col] = stats_head[col].apply(format_number)

        f.write(stats_head.to_markdown(index=False))
        f.write("\n\n")
        
        f.write("## Trends\n\n")
        f.write(f"![Economic & Social Indicators]({country_name.lower().replace(' ', '_')}_economy.png)\n")

    print(f"Report saved to {output_filename}")

    # 4. Generate Plot
    print("Generating simple plots...")
    plt.figure(figsize=(15, 12))
    plt.subplots_adjust(hspace=0.4, wspace=0.3)
    
    # Sort for plotting (oldest first)
    df_plot = df.sort_index(ascending=True)
    df_plot.index = pd.to_datetime(df_plot.index)
    
    plot_indicators = [
        ('GDP (USD)', 'blue', 'GDP (Current USD)'),
        ('GDP Growth (%)', 'orange', 'GDP Growth (%)'),
        ('Population', 'green', 'Population'),
        ('Life Expectancy', 'purple', 'Life Expectancy'),
        ('Inflation (%)', 'red', 'Inflation (%)'),
        ('Unemployment (%)', 'brown', 'Unemployment (%)'),
        ('CO2 Emissions (metric tons per capita)', 'grey', 'CO2 Emissions / Capita'),
        ('Renewable Energy Cons. (% total)', 'cyan', 'Renewable Energy %')
    ]
    
    for i, (col, color, title) in enumerate(plot_indicators):
        if col in df_plot:
            plt.subplot(3, 3, i+1)
            plt.plot(df_plot.index, df_plot[col], marker='o', color=color, markersize=4)
            plt.title(title)
            plt.grid(True, alpha=0.5)

    plot_filename = f"{country_name.lower().replace(' ', '_')}_economy.png"
    plot_path = os.path.join(output_dir, plot_filename)
    plt.savefig(plot_path)
    print(f"Plot saved to {plot_path}")



def main():
    parser = argparse.ArgumentParser(description="Download World Bank Data.")
    parser.add_argument('--term', required=True, help="Country name (e.g. Spain)")
    parser.add_argument('--output', required=True, help="Absolute path to output directory")
    args = parser.parse_args()
    
    download_wb_data(args.term, args.output)

if __name__ == "__main__":
    main()
