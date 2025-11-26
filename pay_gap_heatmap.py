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

def create_beautiful_heatmap():
    """Create a beautiful heatmap for gender pay gap"""
    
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
    
    # Create figure with subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))
    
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
    
    # First heatmap - Red to Green scale
    sns.heatmap(heatmap_df, annot=True, fmt='.2f', cmap='RdYlGn_r', 
                ax=ax1, cbar_kws={'label': 'Pay Ratio'}, 
                linewidths=0.5, linecolor='white')
    ax1.set_title('Gender Pay Gap Heatmap\n(Red = Lower Pay Ratio, Green = Higher Pay Ratio)', 
                  fontsize=14, fontweight='bold', pad=20)
    ax1.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Occupational Category', fontsize=12, fontweight='bold')
    
    # Second heatmap - Blue scale
    sns.heatmap(heatmap_df, annot=True, fmt='.2f', cmap='Blues', 
                ax=ax2, cbar_kws={'label': 'Pay Ratio'}, 
                linewidths=0.5, linecolor='white')
    ax2.set_title('Gender Pay Gap Heatmap\n(Darker Blue = Higher Pay Ratio)', 
                  fontsize=14, fontweight='bold', pad=20)
    ax2.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Occupational Category', fontsize=12, fontweight='bold')
    
    # Add summary statistics
    fig.suptitle('GENDER PAY GAP HEATMAP ANALYSIS (2019-2023)', 
                 fontsize=16, fontweight='bold', y=0.95)
    
    # Calculate and display summary
    all_values = heatmap_df.values.flatten()
    all_values = all_values[~np.isnan(all_values)]
    
    if len(all_values) > 0:
        avg_ratio = np.mean(all_values)
        min_ratio = np.min(all_values)
        max_ratio = np.max(all_values)
        
        summary_text = f'Average Pay Ratio: {avg_ratio:.3f} | Range: {min_ratio:.3f} - {max_ratio:.3f} | Pay Gap: {1-avg_ratio:.1%}'
        
        fig.text(0.5, 0.02, summary_text, ha='center', fontsize=12, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.5", facecolor='lightblue', alpha=0.8))
    
    plt.tight_layout()
    plt.show()
    
    print("Heatmap visualization complete!")

if __name__ == "__main__":
    create_beautiful_heatmap()
