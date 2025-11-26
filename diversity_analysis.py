import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import re
from matplotlib.patches import Rectangle

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def clean_numeric_data(series):
    """Clean numeric data by removing table notes and converting to numeric"""
    # Convert to string and remove common table note patterns
    cleaned = series.astype(str).str.replace(',', '')
    cleaned = cleaned.str.replace(r'table.*note.*', '', regex=True, case=False)
    cleaned = cleaned.str.replace(r'footnote.*', '', regex=True, case=False)
    cleaned = cleaned.str.replace(r'note.*', '', regex=True, case=False)
    cleaned = cleaned.str.replace(r'^\s*$', '0', regex=True)  # Replace empty strings with 0
    
    # Convert to numeric, coercing errors to NaN
    return pd.to_numeric(cleaned, errors='coerce')

def load_and_clean_data():
    """Load and clean all CSV files"""
    folder_path = r"C:\Users\Vaibh\OneDrive\Desktop\DATATHON"
    years = range(2019, 2025)
    dfs = []
    
    for year in years:
        file_path = os.path.join(folder_path, f"{year}.csv")
        if os.path.exists(file_path):
            print(f"Loading {year}.csv...")
            df = pd.read_csv(file_path, encoding='latin1')
            
            # Clean the data
            df = df[df['Occupational group'].notna()]
            
            # Clean numeric columns (Women %, Men %, Indigenous %, PwD %, Visible Minorities %)
            df['Women_Pct'] = clean_numeric_data(df.iloc[:, 3])  # Women %
            df['Men_Pct'] = clean_numeric_data(df.iloc[:, 5])    # Men %
            df['Indigenous_Pct'] = clean_numeric_data(df.iloc[:, 7])  # Indigenous %
            df['PwD_Pct'] = clean_numeric_data(df.iloc[:, 9])    # Persons with Disabilities %
            df['Visible_Minorities_Pct'] = clean_numeric_data(df.iloc[:, 11])  # Visible Minorities %
            
            # Add total employees for context
            df['Total_Employees'] = clean_numeric_data(df.iloc[:, 1])
            
            # Add Year column
            df['Year'] = year
            
            # Remove rows where all diversity percentages are NaN or 0 (outliers/small groups)
            diversity_cols = ['Women_Pct', 'Men_Pct', 'Indigenous_Pct', 'PwD_Pct', 'Visible_Minorities_Pct']
            df = df.dropna(subset=diversity_cols, how='all')
            
            # Remove groups with very small sample sizes (less than 50 employees)
            df = df[df['Total_Employees'] >= 50]
            
            # Remove groups where all diversity metrics are 0 (likely outliers)
            df = df[~((df['Women_Pct'] == 0) & (df['Men_Pct'] == 0) & 
                     (df['Indigenous_Pct'] == 0) & (df['PwD_Pct'] == 0) & 
                     (df['Visible_Minorities_Pct'] == 0))]
            
            dfs.append(df)
            print(f"  - Loaded {len(df)} occupational groups for {year}")
    
    # Combine all years
    data = pd.concat(dfs, ignore_index=True)
    print(f"\nTotal combined data: {len(data)} records across {len(years)} years")
    return data

def select_occupational_groups(data):
    """Select 5 diverse occupational groups for comparison"""
    # Get groups that appear in most years and have good data coverage
    group_counts = data['Occupational group'].value_counts()
    
    # Select groups that appear in at least 4 years and have substantial employee counts
    reliable_groups = []
    for group in group_counts.index:
        group_data = data[data['Occupational group'] == group]
        if len(group_data) >= 4 and group_data['Total_Employees'].mean() > 1000:
            reliable_groups.append(group)
    
    # Select 5 diverse groups from different sectors
    selected_groups = []
    categories = {
        'Technology': ['IT:', 'EL:'],
        'Administrative': ['AV:', 'CT:'],
        'Social Services': ['EB:', 'EC:'],
        'Operations': ['CX:', 'AO:'],
        'Professional': ['AU:', 'AS:']
    }
    
    for category, keywords in categories.items():
        for group in reliable_groups:
            if any(keyword in group for keyword in keywords):
                if group not in selected_groups:
                    selected_groups.append(group)
                    break
            if len(selected_groups) >= 5:
                break
        if len(selected_groups) >= 5:
            break
    
    # If we don't have 5 yet, add more from the reliable groups
    while len(selected_groups) < 5 and len(selected_groups) < len(reliable_groups):
        for group in reliable_groups:
            if group not in selected_groups:
                selected_groups.append(group)
                break
    
    print(f"Selected occupational groups: {selected_groups}")
    return selected_groups[:5]

def create_multi_histogram(data, selected_groups):
    """Create small (half-page) figures per metric with legend below."""
    
    # Filter data for selected groups
    filtered_data = data[data['Occupational group'].isin(selected_groups)].copy()
    
    # Dimensions: 12.5 cm by 10 cm ≈ (4.92 x 3.94) inches
    fig_size_inches = (4.92, 3.94)
    
    # Define diversity metrics and their colors
    metrics = {
        'Women_Pct': {'name': 'Women (%)', 'color': '#FF6B6B'},
        'Indigenous_Pct': {'name': 'Indigenous Peoples (%)', 'color': '#4ECDC4'},
        'PwD_Pct': {'name': 'Persons with Disabilities (%)', 'color': '#45B7D1'},
        'Visible_Minorities_Pct': {'name': 'Visible Minorities (%)', 'color': '#96CEB4'},
        'Men_Pct': {'name': 'Men (%)', 'color': '#FFEAA7'}
    }
    
    for metric, info in metrics.items():
        fig, ax = plt.subplots(figsize=fig_size_inches)
        
        # Plot each selected group
        for group in selected_groups:
            group_data = filtered_data[filtered_data['Occupational group'] == group]
            if group_data.empty:
                continue
            years = group_data['Year'].values
            values = group_data[metric].values
            valid_mask = ~np.isnan(values)
            years = years[valid_mask]
            values = values[valid_mask]
            if len(values) == 0:
                continue
            legend_label = group.split(':', 1)[1].strip() if ':' in group else group
            ax.plot(years, values, marker='o', linewidth=1.5, markersize=3.5, label=legend_label)
        
        # Title and axes
        ax.set_title(info['name'], fontsize=9, fontweight='bold')
        ax.set_xlabel('Year', fontsize=8)
        ax.set_ylabel('Percentage (%)', fontsize=8)
        ax.set_xticks(range(2019, 2025))
        ax.tick_params(axis='both', labelsize=7)
        ax.grid(True, alpha=0.3)
        
        # Pooled trend line
        all_years, all_values = [], []
        for group in selected_groups:
            group_data = filtered_data[filtered_data['Occupational group'] == group]
            if group_data.empty:
                continue
            y = group_data[metric].values
            t = group_data['Year'].values
            mask = ~np.isnan(y)
            all_years.extend(t[mask])
            all_values.extend(y[mask])
        if len(all_values) > 1:
            z = np.polyfit(all_years, all_values, 1)
            p = np.poly1d(z)
            yrs = np.arange(2019, 2025)
            ax.plot(yrs, p(yrs), linestyle='--', alpha=0.7, color='red', linewidth=1)
        
        # Legend below the plot to suit narrow width (slightly larger font)
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.32), ncol=2, fontsize=8, frameon=False)
        plt.tight_layout()
        plt.show()
    
    return filtered_data

def create_detailed_analysis(data, selected_groups):
    """Create detailed analysis and summary statistics"""
    
    print("\n" + "="*80)
    print("DETAILED DIVERSITY ANALYSIS")
    print("="*80)
    
    for group in selected_groups:
        group_data = data[data['Occupational group'] == group]
        print(f"\n{group}:")
        print("-" * len(group))
        
        # Calculate statistics for each metric
        metrics = ['Women_Pct', 'Indigenous_Pct', 'PwD_Pct', 'Visible_Minorities_Pct', 'Men_Pct']
        metric_names = ['Women', 'Indigenous Peoples', 'Persons with Disabilities', 
                       'Visible Minorities', 'Men']
        
        for metric, name in zip(metrics, metric_names):
            values = group_data[metric].dropna()
            if len(values) > 0:
                print(f"  {name:25}: {values.mean():.1f}% (avg), "
                      f"{values.min():.1f}%-{values.max():.1f}% (range)")
            else:
                print(f"  {name:25}: No data available")
        
        # Show trend
        years = group_data['Year'].values
        if len(years) > 1:
            women_trend = group_data['Women_Pct'].dropna()
            if len(women_trend) > 1:
                trend = "increasing" if women_trend.iloc[-1] > women_trend.iloc[0] else "decreasing"
                print(f"  Women representation trend: {trend}")

def main():
    """Main function to run the analysis"""
    print("Loading and cleaning data...")
    data = load_and_clean_data()
    
    print("\nSelecting occupational groups for analysis...")
    # Use the 6 specific occupational groups with codes and full names
    selected_groups = [
        'EC: Economics and Social Science Services',
        'IT: Information Technology',
        'PA: Program and Administrative Services',
        'SV: Operational Services',
        'EB: Education and Library Science',
        'TC: Technical Services'
    ]
    print(f"Selected occupational groups: {selected_groups}")
    
    print("\nCreating multi-histogram visualization...")
    filtered_data = create_multi_histogram(data, selected_groups)
    
    print("\nGenerating detailed analysis...")
    create_detailed_analysis(filtered_data, selected_groups)
    
    # Save the cleaned data for further analysis
    filtered_data.to_csv('cleaned_diversity_data.csv', index=False)
    print(f"\nCleaned data saved to 'cleaned_diversity_data.csv'")
    print(f"Analysis complete! Visualized {len(selected_groups)} occupational groups over 6 years.")

if __name__ == "__main__":
    main()
