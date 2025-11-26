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

def create_beautiful_trend_lines():
    """Create beautiful trend line visualization for gender pay gap"""
    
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
    
    # Prepare data
    years = [2019, 2020, 2021, 2022, 2023]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    # Create trend lines for each occupation
    for i, occupation in enumerate(target_occupations):
        occ_data = filtered_data[filtered_data['Occupation'] == occupation]
        if not occ_data.empty:
            values = [occ_data[str(year)].iloc[0] for year in years]
            
            # Remove NaN values for plotting
            valid_years = [year for year, val in zip(years, values) if not np.isnan(val)]
            valid_values = [val for val in values if not np.isnan(val)]
            
            if valid_values:
                # Create the trend line
                line = ax.plot(valid_years, valid_values, marker='o', linewidth=3, 
                             markersize=8, label=occupation.split(',')[0], 
                             color=colors[i], alpha=0.8)
                
                # Add value labels on each point
                for year, value in zip(valid_years, valid_values):
                    ax.annotate(f'{value:.2f}', (year, value), 
                               textcoords="offset points", xytext=(0,15), ha='center',
                               fontsize=9, fontweight='bold',
                               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', 
                                       alpha=0.8, edgecolor=colors[i], linewidth=1))
                
                # Add trend arrow
                if len(valid_values) >= 2:
                    start_val = valid_values[0]
                    end_val = valid_values[-1]
                    if end_val > start_val:
                        ax.annotate('↗', xy=(valid_years[-1], end_val), 
                                   xytext=(valid_years[-1] + 0.1, end_val + 0.05),
                                   fontsize=16, color='green', fontweight='bold')
                    elif end_val < start_val:
                        ax.annotate('↘', xy=(valid_years[-1], end_val), 
                                   xytext=(valid_years[-1] + 0.1, end_val - 0.05),
                                   fontsize=16, color='red', fontweight='bold')
    
    # Customize the chart
    ax.set_xlabel('Year', fontsize=14, fontweight='bold')
    ax.set_ylabel('Gender Pay Ratio (Women/Men)', fontsize=14, fontweight='bold')
    ax.set_title('Gender Pay Gap Trends Over Time (2019-2023)\nWomen\'s Earnings as Percentage of Men\'s Earnings', 
                 fontsize=16, fontweight='bold', pad=20)
    
    # Add reference lines
    ax.axhline(y=1.0, color='red', linestyle='--', linewidth=2, alpha=0.7, label='Equal Pay (1.0)')
    ax.axhline(y=0.8, color='orange', linestyle='--', linewidth=1, alpha=0.5, label='80% Threshold')
    ax.axhline(y=0.7, color='darkred', linestyle=':', linewidth=1, alpha=0.5, label='70% Threshold')
    
    # Legend and grid
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_ylim(0.4, 1.1)
    ax.set_xlim(2018.5, 2023.5)
    
    # Background styling
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('white')
    
    # Add trend analysis text
    trend_text = """
    Trend Analysis:
    ↗ = Improving (Pay gap closing)
    ↘ = Worsening (Pay gap widening)
    """
    ax.text(0.02, 0.98, trend_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=dict(boxstyle="round,pad=0.5", 
            facecolor='lightyellow', alpha=0.8))
    
    plt.tight_layout()
    plt.show()
    
    print("Trend lines visualization complete!")

if __name__ == "__main__":
    create_beautiful_trend_lines()
