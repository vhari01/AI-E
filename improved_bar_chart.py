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

def create_improved_bar_chart():
    """Create an improved, more beautiful bar chart for gender pay gap"""
    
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
    
    # Create figure with 10cm x 13cm proportions (3.94 x 5.12 inches)
    fig, ax = plt.subplots(figsize=(3.94, 5.12))
    
    # Prepare data for visualization
    years = [2019, 2020, 2021, 2022, 2023]
    
    # Beautiful gradient colors for each year
    colors = {
        2019: '#FF6B6B',  # Coral Red
        2020: '#4ECDC4',  # Turquoise
        2021: '#45B7D1',  # Sky Blue
        2022: '#96CEB4',  # Mint Green
        2023: '#FFEAA7'   # Soft Yellow
    }
    
    # Create grouped bar chart with better spacing for square format
    x_pos = np.arange(len(target_occupations))
    width = 0.12  # Narrower bars for better fit
    
    # Create bars for each year
    bars_list = []
    for i, year in enumerate(years):
        year_data = []
        for occupation in target_occupations:
            occ_data = filtered_data[filtered_data['Occupation'] == occupation]
            if not occ_data.empty:
                year_data.append(occ_data[str(year)].iloc[0])
            else:
                year_data.append(0)
        
        # Create bars with gradient effect
        bars = ax.bar(x_pos + i*width, year_data, width, 
                     label=f'{year}', alpha=0.9, color=colors[year],
                     edgecolor='white', linewidth=2,
                     capsize=3)
        bars_list.append(bars)
        
        # Add value labels on bars with better positioning
        for j, value in enumerate(year_data):
            if not np.isnan(value) and value > 0:
                # Color the text based on how close to 1.0 (equal pay)
                text_color = 'white' if value < 0.8 else 'black'
                ax.text(x_pos[j] + i*width, value + 0.02, f'{value:.2f}', 
                       ha='center', va='bottom', fontsize=7, fontweight='bold',
                       color=text_color, 
                       bbox=dict(boxstyle="round,pad=0.2", facecolor='black' if value < 0.8 else 'white', 
                               alpha=0.9, edgecolor=colors[year], linewidth=1))
    
    # Customize the chart with better styling for smaller figure
    ax.set_xlabel('Occupational Categories', fontsize=10, fontweight='bold', color='#2C3E50')
    ax.set_ylabel('Gender Pay Ratio (Women/Men)', fontsize=10, fontweight='bold', color='#2C3E50')
    ax.set_title('GENDER PAY GAP ANALYSIS (2019-2023)\nWomen\'s Earnings as % of Men\'s', 
                 fontsize=12, fontweight='bold', color='#2C3E50', pad=15)
    
    # Better occupation name formatting for square layout
    short_names = []
    for name in target_occupations:
        if ',' in name:
            short_name = name.split(',')[0]
        else:
            short_name = name[:20] + '...' if len(name) > 20 else name
        short_names.append(short_name)
    
    ax.set_xticks(x_pos + width * 2)
    ax.set_xticklabels(short_names, rotation=45, ha='right', fontsize=8, fontweight='bold')
    
    # Add multiple reference lines with better styling
    ax.axhline(y=1.0, color='#E74C3C', linestyle='-', linewidth=3, alpha=0.8, label='Equal Pay (1.0)')
    ax.axhline(y=0.8, color='#F39C12', linestyle='--', linewidth=2, alpha=0.7, label='80% Threshold')
    ax.axhline(y=0.7, color='#8E44AD', linestyle=':', linewidth=2, alpha=0.6, label='70% Threshold')
    
    # Enhanced legend - positioned for smaller layout
    legend = ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8, 
                      frameon=True, fancybox=True, shadow=True, ncol=1)
    legend.get_frame().set_facecolor('#F8F9FA')
    legend.get_frame().set_alpha(0.9)
    
    # Better grid
    ax.grid(True, alpha=0.3, axis='y', linestyle='--', linewidth=0.8)
    ax.set_axisbelow(True)
    
    # Enhanced background
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('white')
    
    # Better y-axis limits and ticks - more compact scale
    ax.set_ylim(0, 1.0)  # Focus on the relevant range
    ax.set_yticks([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    ax.set_yticklabels(['0.1', '0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8', '0.9', '1.0'], fontsize=8)
    
    # Add subtle border
    for spine in ax.spines.values():
        spine.set_edgecolor('#BDC3C7')
        spine.set_linewidth(2)
    
    # Add summary statistics box
    all_values = []
    for year in years:
        for occupation in target_occupations:
            occ_data = filtered_data[filtered_data['Occupation'] == occupation]
            if not occ_data.empty:
                value = occ_data[str(year)].iloc[0]
                if not np.isnan(value):
                    all_values.append(value)
    
    if all_values:
        avg_ratio = np.mean(all_values)
        min_ratio = np.min(all_values)
        max_ratio = np.max(all_values)
        
        summary_text = f'AVERAGE PAY RATIO: {avg_ratio:.3f}\nRANGE: {min_ratio:.3f} - {max_ratio:.3f}\nPAY GAP: {1-avg_ratio:.1%}'
        
        ax.text(0.02, 0.98, summary_text, transform=ax.transAxes, fontsize=8,
                verticalalignment='top', fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.4", facecolor='lightblue', alpha=0.9,
                         edgecolor='#3498DB', linewidth=1))
    
    plt.tight_layout()
    plt.show()
    
    print("Improved bar chart visualization complete!")

if __name__ == "__main__":
    create_improved_bar_chart()
