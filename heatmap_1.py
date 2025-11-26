import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set beautiful style
plt.style.use('default')
sns.set_palette("husl")

def clean_pay_ratio_data(value):
    """Clean pay ratio data by removing quality indicators (A, B, C, D, E)"""
    if pd.isna(value) or value == '':
        return np.nan
    
    # Convert to string and remove quality indicators
    cleaned = str(value).replace('A', '').replace('B', '').replace('C', '').replace('D', '').replace('E', '')
    
    try:
        return float(cleaned)
    except:
        return np.nan

def load_pay_gap_data():
    """Load and clean the gender pay gap data"""
    print("Loading gender pay gap data...")
    
    # Read the CSV file with proper encoding
    try:
        df = pd.read_csv('Book 1(Sheet1).csv', encoding='utf-8')
    except UnicodeDecodeError:
        try:
            df = pd.read_csv('Book 1(Sheet1).csv', encoding='latin1')
        except:
            df = pd.read_csv('Book 1(Sheet1).csv', encoding='cp1252')
    
    # Clean the data
    data = []
    years = [2019, 2020, 2021, 2022, 2023]
    
    for idx, row in df.iterrows():
        occupation = row.iloc[0]
        stat_type = row.iloc[1]
        
        # Skip header rows and empty rows
        if pd.isna(occupation) or occupation in ['Geography and age group', 'National Occupational Classification (NOC)6', 'All occupations']:
            continue
            
        # Skip if not average
        if 'Average' not in stat_type:
            continue
            
        # Extract the 5 years of data
        values = []
        for i in range(2, 7):  # Columns 2-6 contain 2019-2023 data
            value = clean_pay_ratio_data(row.iloc[i])
            values.append(value)
        
        # Create data entry
        entry = {
            'Occupation': occupation,
            '2019': values[0],
            '2020': values[1], 
            '2021': values[2],
            '2022': values[3],
            '2023': values[4]
        }
        data.append(entry)
    
    return pd.DataFrame(data)

def create_heatmap_1():
    """Create the first heatmap - Red to Green scale with enhanced styling"""
    
    # Load data
    data = load_pay_gap_data()
    
    # Filter for the 6 specified occupational categories
    target_occupations = [
        'Business, finance and administration occupations',
        'Health occupations', 
        'Occupations in education, law and social, community and government services',
        'Sales and service occupations',
        'Trades, transport and equipment operators and related occupations',
        'Occupations in manufacturing and utilities'
    ]
    
    # Filter data for target occupations
    filtered_data = data[data['Occupation'].isin(target_occupations)].copy()
    
    # Create figure
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Prepare heatmap data
    years = [2019, 2020, 2021, 2022, 2023]
    heatmap_data = []
    
    for occupation in target_occupations:
        occ_data = filtered_data[filtered_data['Occupation'] == occupation]
        if not occ_data.empty:
            row = [occ_data[str(year)].iloc[0] for year in years]
            heatmap_data.append(row)
        else:
            heatmap_data.append([0] * len(years))
    
    # Create DataFrame for heatmap
    heatmap_df = pd.DataFrame(heatmap_data, 
                             index=[name.split(',')[0] for name in target_occupations],
                             columns=years)
    
    # Create the heatmap with enhanced styling
    sns.heatmap(heatmap_df, 
                annot=True, 
                fmt='.2f', 
                cmap='RdYlGn_r',  # Red-Yellow-Green reversed
                ax=ax, 
                cbar_kws={'label': 'Gender Pay Ratio (Women/Men)', 'shrink': 0.8},
                linewidths=1, 
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 12, 'fontweight': 'bold'})
    
    # Enhanced styling
    ax.set_title('HEATMAP 1: Gender Pay Gap Analysis (2019-2023)\nRed = Lower Pay Ratio (Worse), Green = Higher Pay Ratio (Better)', 
                 fontsize=16, fontweight='bold', pad=25, color='#2C3E50')
    ax.set_xlabel('Year', fontsize=14, fontweight='bold', color='#2C3E50')
    ax.set_ylabel('Occupational Category', fontsize=14, fontweight='bold', color='#2C3E50')
    
    # Better tick labels
    ax.set_xticklabels(years, fontsize=12, fontweight='bold')
    ax.set_yticklabels(ax.get_yticklabels(), fontsize=11, fontweight='bold')
    
    # Add reference lines
    for i in range(len(years) + 1):
        ax.axvline(x=i, color='white', linewidth=2)
    for i in range(len(target_occupations) + 1):
        ax.axhline(y=i, color='white', linewidth=2)
    
    # Add summary statistics
    all_values = heatmap_df.values.flatten()
    all_values = all_values[~np.isnan(all_values)]
    
    if len(all_values) > 0:
        avg_ratio = np.mean(all_values)
        min_ratio = np.min(all_values)
        max_ratio = np.max(all_values)
        
        # Create a text box with statistics
        stats_text = f'STATISTICS:\nAverage: {avg_ratio:.3f}\nMin: {min_ratio:.3f}\nMax: {max_ratio:.3f}\nGap: {1-avg_ratio:.1%}'
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=11,
                verticalalignment='top', fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.6", facecolor='lightyellow', alpha=0.9,
                         edgecolor='#F39C12', linewidth=2))
    
    # Color bar styling
    cbar = ax.collections[0].colorbar
    cbar.ax.tick_params(labelsize=11)
    cbar.set_label('Gender Pay Ratio', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.show()
    
    print("Heatmap 1 (Red-Green) visualization complete!")

if __name__ == "__main__":
    create_heatmap_1()
