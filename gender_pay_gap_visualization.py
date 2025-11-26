import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
from matplotlib.patches import Circle, Rectangle
import matplotlib.patches as mpatches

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
            
        # Skip if not average or median
        if 'Average' not in stat_type and 'Median' not in stat_type:
            continue
            
        # Extract the 5 years of data
        values = []
        for i in range(2, 7):  # Columns 2-6 contain 2019-2023 data
            value = clean_pay_ratio_data(row.iloc[i])
            values.append(value)
        
        # Create data entry
        entry = {
            'Occupation': occupation,
            'Stat_Type': 'Average' if 'Average' in stat_type else 'Median',
            '2019': values[0],
            '2020': values[1], 
            '2021': values[2],
            '2022': values[3],
            '2023': values[4]
        }
        data.append(entry)
    
    return pd.DataFrame(data)

def create_special_gender_pay_gap_plot(data):
    """Create a special visualization for gender pay gap"""
    
    # Filter for the 6 specified occupational categories
    target_occupations = [
        'Business, finance and administration occupations',
        'Health occupations', 
        'Occupations in education, law and social, community and government services',
        'Sales and service occupations',
        'Trades, transport and equipment operators and related occupations',
        'Occupations in manufacturing and utilities'
    ]
    
    # Filter data for target occupations and average pay ratios
    filtered_data = data[
        (data['Occupation'].isin(target_occupations)) & 
        (data['Stat_Type'] == 'Average')
    ].copy()
    
    # Create figure with special layout
    fig = plt.figure(figsize=(20, 14))
    
    # Create a grid layout
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 0.5], width_ratios=[1, 1], 
                         hspace=0.3, wspace=0.3)
    
    # Main plot - Circular/Radar style visualization
    ax_main = fig.add_subplot(gs[0, :])
    
    # Prepare data for visualization
    years = [2019, 2020, 2021, 2022, 2023]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    # Create a special "pay gap bridge" visualization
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
        
        # Create bars showing the pay gap (women's earnings as % of men's)
        bars = ax_main.bar(x_pos + i*width, year_data, width, 
                          label=f'{year}', alpha=0.8, color=colors[i % len(colors)])
        
        # Add value labels on bars
        for j, value in enumerate(year_data):
            if not np.isnan(value) and value > 0:
                ax_main.text(x_pos[j] + i*width, value + 0.01, f'{value:.2f}', 
                           ha='center', va='bottom', fontsize=9, fontweight='bold',
                           color='white', 
                           bbox=dict(boxstyle="round,pad=0.2", facecolor='black', alpha=0.8))
    
    # Customize main plot
    ax_main.set_xlabel('Occupational Categories', fontsize=14, fontweight='bold')
    ax_main.set_ylabel('Gender Pay Ratio (Women/Men)', fontsize=14, fontweight='bold')
    ax_main.set_title('Gender Pay Gap Across Occupational Categories (2019-2023)\nWomen\'s Earnings as Percentage of Men\'s Earnings', 
                     fontsize=16, fontweight='bold', pad=20)
    
    # Shorten occupation names for better display
    short_names = [name.split(',')[0] if ',' in name else name[:20] + '...' if len(name) > 20 else name 
                   for name in target_occupations]
    ax_main.set_xticks(x_pos + width * 2)
    ax_main.set_xticklabels(short_names, rotation=45, ha='right')
    
    # Add reference line at 1.0 (equal pay)
    ax_main.axhline(y=1.0, color='red', linestyle='--', linewidth=2, alpha=0.7, label='Equal Pay (1.0)')
    ax_main.axhline(y=0.8, color='orange', linestyle='--', linewidth=1, alpha=0.5, label='80% Threshold')
    
    ax_main.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax_main.grid(True, alpha=0.3, axis='y')
    ax_main.set_ylim(0, 1.2)
    
    # Subplot 1: Heatmap of pay gaps
    ax_heatmap = fig.add_subplot(gs[1, 0])
    
    # Create heatmap data
    heatmap_data = []
    for occupation in target_occupations:
        occ_data = filtered_data[filtered_data['Occupation'] == occupation]
        if not occ_data.empty:
            row = [occ_data[str(year)].iloc[0] for year in years]
            heatmap_data.append(row)
        else:
            heatmap_data.append([0] * len(years))
    
    heatmap_df = pd.DataFrame(heatmap_data, 
                             index=[name.split(',')[0] for name in target_occupations],
                             columns=years)
    
    sns.heatmap(heatmap_df, annot=True, fmt='.2f', cmap='RdYlGn_r', 
                ax=ax_heatmap, cbar_kws={'label': 'Pay Ratio'})
    ax_heatmap.set_title('Pay Gap Heatmap', fontsize=12, fontweight='bold')
    ax_heatmap.set_xlabel('Year')
    ax_heatmap.set_ylabel('')
    
    # Subplot 2: Trend lines
    ax_trend = fig.add_subplot(gs[1, 1])
    
    for i, occupation in enumerate(target_occupations):
        occ_data = filtered_data[filtered_data['Occupation'] == occupation]
        if not occ_data.empty:
            values = [occ_data[str(year)].iloc[0] for year in years]
            # Remove NaN values for plotting
            valid_years = [year for year, val in zip(years, values) if not np.isnan(val)]
            valid_values = [val for val in values if not np.isnan(val)]
            
            if valid_values:
                ax_trend.plot(valid_years, valid_values, marker='o', linewidth=2, 
                             markersize=6, label=occupation.split(',')[0], color=colors[i])
    
    ax_trend.set_title('Pay Gap Trends Over Time', fontsize=12, fontweight='bold')
    ax_trend.set_xlabel('Year')
    ax_trend.set_ylabel('Pay Ratio')
    ax_trend.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
    ax_trend.grid(True, alpha=0.3)
    ax_trend.axhline(y=1.0, color='red', linestyle='--', alpha=0.7)
    ax_trend.set_ylim(0.4, 1.1)
    
    # Summary statistics
    ax_summary = fig.add_subplot(gs[2, :])
    ax_summary.axis('off')
    
    # Calculate summary statistics
    all_values = []
    for year in years:
        year_values = []
        for occupation in target_occupations:
            occ_data = filtered_data[filtered_data['Occupation'] == occupation]
            if not occ_data.empty:
                value = occ_data[str(year)].iloc[0]
                if not np.isnan(value):
                    year_values.append(value)
        if year_values:
            all_values.extend(year_values)
    
    if all_values:
        avg_pay_ratio = np.mean(all_values)
        min_pay_ratio = np.min(all_values)
        max_pay_ratio = np.max(all_values)
        
        summary_text = f"""
        GENDER PAY GAP SUMMARY (2019-2023)
        Average Pay Ratio: {avg_pay_ratio:.3f} (Women earn {avg_pay_ratio*100:.1f}% of men's wages)
        Range: {min_pay_ratio:.3f} - {max_pay_ratio:.3f}
        Pay Gap: {1-avg_pay_ratio:.3f} (Women earn {1-avg_pay_ratio:.1%} less than men)
        """
        
        ax_summary.text(0.5, 0.5, summary_text, ha='center', va='center', 
                       fontsize=14, fontweight='bold',
                       bbox=dict(boxstyle="round,pad=1", facecolor='lightblue', alpha=0.8))
    
    plt.suptitle('SPECIAL GENDER PAY GAP ANALYSIS', fontsize=20, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.show()

def create_pay_gap_radar_chart(data):
    """Create a radar chart showing pay gaps"""
    
    # Filter data
    target_occupations = [
        'Business, finance and administration occupations',
        'Health occupations', 
        'Occupations in education, law and social, community and government services',
        'Sales and service occupations',
        'Trades, transport and equipment operators and related occupations',
        'Occupations in manufacturing and utilities'
    ]
    
    filtered_data = data[
        (data['Occupation'].isin(target_occupations)) & 
        (data['Stat_Type'] == 'Average')
    ].copy()
    
    # Create radar chart
    fig, ax = plt.subplots(figsize=(12, 12), subplot_kw=dict(projection='polar'))
    
    # Prepare data for radar chart
    years = [2019, 2020, 2021, 2022, 2023]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    
    # Calculate angles for each occupation
    angles = np.linspace(0, 2 * np.pi, len(target_occupations), endpoint=False).tolist()
    angles += angles[:1]  # Complete the circle
    
    for i, year in enumerate(years):
        values = []
        for occupation in target_occupations:
            occ_data = filtered_data[filtered_data['Occupation'] == occupation]
            if not occ_data.empty:
                value = occ_data[str(year)].iloc[0]
                values.append(value if not np.isnan(value) else 0)
            else:
                values.append(0)
        
        values += values[:1]  # Complete the circle
        
        # Plot the radar chart
        ax.plot(angles, values, 'o-', linewidth=2, label=f'{year}', color=colors[i])
        ax.fill(angles, values, alpha=0.25, color=colors[i])
    
    # Customize the radar chart
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels([name.split(',')[0] for name in target_occupations], fontsize=10)
    ax.set_ylim(0, 1.2)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=8)
    ax.grid(True)
    
    # Add reference circle at 1.0 (equal pay)
    ax.axhline(y=1.0, color='red', linestyle='--', linewidth=2, alpha=0.7)
    
    plt.title('Gender Pay Gap Radar Chart\nWomen\'s Earnings as % of Men\'s Earnings', 
              fontsize=16, fontweight='bold', pad=30)
    plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
    plt.tight_layout()
    plt.show()

def main():
    """Main function to create special gender pay gap visualizations"""
    print("Creating special gender pay gap visualizations...")
    
    # Load data
    data = load_pay_gap_data()
    print(f"Loaded {len(data)} records")
    
    # Create special visualization
    print("\nCreating special pay gap visualization...")
    create_special_gender_pay_gap_plot(data)
    
    # Create radar chart
    print("\nCreating radar chart...")
    create_pay_gap_radar_chart(data)
    
    print("\nSpecial gender pay gap visualizations complete!")

if __name__ == "__main__":
    main()
