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

def create_beautiful_bar_chart():
    """Create a beautiful bar chart for gender pay gap"""
    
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
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Prepare data for visualization
    years = [2019, 2020, 2021, 2022, 2023]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    
    # Create grouped bar chart
    x_pos = np.arange(len(target_occupations))
    width = 0.15
    
    for i, year in enumerate(years):
        year_data = []
        for occupation in target_occupations:
            occ_data = filtered_data[filtered_data['Occupation'] == occupation]
            if not occ_data.empty:
                year_data.append(occ_data[str(year)].iloc[0])
            else:
                year_data.append(0)
        
        # Create bars
        bars = ax.bar(x_pos + i*width, year_data, width, 
                     label=f'{year}', alpha=0.8, color=colors[i],
                     edgecolor='white', linewidth=1.5)
        
        # Add value labels on bars
        for j, value in enumerate(year_data):
            if not np.isnan(value) and value > 0:
                ax.text(x_pos[j] + i*width, value + 0.01, f'{value:.2f}', 
                       ha='center', va='bottom', fontsize=9, fontweight='bold',
                       color='white', 
                       bbox=dict(boxstyle="round,pad=0.2", facecolor='black', alpha=0.8))
    
    # Customize the chart
    ax.set_xlabel('Occupational Categories', fontsize=14, fontweight='bold')
    ax.set_ylabel('Gender Pay Ratio (Women/Men)', fontsize=14, fontweight='bold')
    ax.set_title('Gender Pay Gap Across Occupational Categories (2019-2023)\nWomen\'s Earnings as Percentage of Men\'s Earnings', 
                 fontsize=16, fontweight='bold', pad=20)
    
    # Shorten occupation names for better display
    short_names = [name.split(',')[0] if ',' in name else name[:25] + '...' if len(name) > 25 else name 
                   for name in target_occupations]
    ax.set_xticks(x_pos + width * 2)
    ax.set_xticklabels(short_names, rotation=45, ha='right', fontsize=11)
    
    # Add reference lines
    ax.axhline(y=1.0, color='red', linestyle='--', linewidth=2, alpha=0.7, label='Equal Pay (1.0)')
    ax.axhline(y=0.8, color='orange', linestyle='--', linewidth=1, alpha=0.5, label='80% Threshold')
    
    # Legend and grid
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=11)
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_ylim(0, 1.2)
    
    # Background styling
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('white')
    
    plt.tight_layout()
    plt.show()
    
    print("Bar chart visualization complete!")

if __name__ == "__main__":
    create_beautiful_bar_chart()
