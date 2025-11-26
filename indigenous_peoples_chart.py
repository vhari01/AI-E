import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set beautiful style
plt.style.use('default')
sns.set_palette("husl")

def clean_numeric_data(series):
    """Clean numeric data by removing table notes and converting to numeric"""
    cleaned = series.astype(str).str.replace(',', '')
    cleaned = cleaned.str.replace(r'table.*note.*', '', regex=True, case=False)
    cleaned = cleaned.str.replace(r'footnote.*', '', regex=True, case=False)
    cleaned = cleaned.str.replace(r'note.*', '', regex=True, case=False)
    cleaned = cleaned.str.replace(r'^\s*$', '0', regex=True)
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
            
            # Clean numeric columns
            df['Women_Pct'] = clean_numeric_data(df.iloc[:, 3])
            df['Men_Pct'] = clean_numeric_data(df.iloc[:, 5])
            df['Indigenous_Pct'] = clean_numeric_data(df.iloc[:, 7])
            df['PwD_Pct'] = clean_numeric_data(df.iloc[:, 9])
            df['Visible_Minorities_Pct'] = clean_numeric_data(df.iloc[:, 11])
            df['Total_Employees'] = clean_numeric_data(df.iloc[:, 1])
            
            # Add Year column
            df['Year'] = year
            
            # Remove outliers and small groups
            diversity_cols = ['Women_Pct', 'Men_Pct', 'Indigenous_Pct', 'PwD_Pct', 'Visible_Minorities_Pct']
            df = df.dropna(subset=diversity_cols, how='all')
            df = df[df['Total_Employees'] >= 50]
            df = df[~((df['Women_Pct'] == 0) & (df['Men_Pct'] == 0) & 
                     (df['Indigenous_Pct'] == 0) & (df['PwD_Pct'] == 0) & 
                     (df['Visible_Minorities_Pct'] == 0))]
            
            dfs.append(df)
    
    return pd.concat(dfs, ignore_index=True)

def create_indigenous_peoples_chart():
    """Create a separate chart for Indigenous Peoples with separate legend"""
    
    # Load data
    data = load_and_clean_data()
    
    # Select 6 occupational groups
    selected_groups = [
        'EC: Economics and Social Science Services',
        'IT: Information Technology',
        'PA: Program and Administrative Services',
        'SV: Operational Services',
        'EB: Education and Library Science',
        'TC: Technical Services'
    ]
    
    # Filter data for selected groups
    filtered_data = data[data['Occupational group'].isin(selected_groups)].copy()
    
    # Create figure with more space for legend
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8), 
                                   gridspec_kw={'width_ratios': [3, 1]})
    
    # Prepare data for Indigenous Peoples
    years = [2019, 2020, 2021, 2022, 2023, 2024]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    # Create the main chart
    for i, group in enumerate(selected_groups):
        group_data = filtered_data[filtered_data['Occupational group'] == group]
        
        if not group_data.empty:
            values = []
            for year in years:
                year_data = group_data[group_data['Year'] == year]
                if not year_data.empty:
                    values.append(year_data['Indigenous_Pct'].iloc[0])
                else:
                    values.append(0)
            
            # Remove NaN values for plotting
            valid_years = [year for year, val in zip(years, values) if not np.isnan(val)]
            valid_values = [val for val in values if not np.isnan(val)]
            
            if valid_values:
                group_full = group.split(':', 1)[1].strip() if ':' in group else group
                ax1.plot(valid_years, valid_values, marker='o', linewidth=2, 
                        markersize=6, label=group_full, color=colors[i])
                
                # Add value labels on points
                for year, value in zip(valid_years, valid_values):
                    ax1.annotate(f'{value:.1f}%', (year, value), 
                               textcoords="offset points", xytext=(0,10), ha='center',
                               fontsize=8, fontweight='bold',
                               bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.8))
    
    # Customize the main chart
    ax1.set_title('Indigenous Peoples Representation Across Occupational Groups (2019-2024)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax1.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Indigenous Peoples Percentage (%)', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(years)
    ax1.set_ylim(0, max([max(filtered_data[filtered_data['Occupational group'] == group]['Indigenous_Pct'].dropna()) 
                        for group in selected_groups if not filtered_data[filtered_data['Occupational group'] == group].empty]) * 1.1)
    
    # Create separate legend in the second subplot
    ax2.axis('off')  # Turn off the second subplot
    
    # Get legend handles and labels from the main plot
    handles, labels = ax1.get_legend_handles_labels()
    
    # Create legend in the separate subplot
    legend = ax2.legend(handles, labels, loc='center', fontsize=10, 
                       frameon=True, fancybox=True, shadow=True)
    legend.get_frame().set_facecolor('#F8F9FA')
    legend.get_frame().set_alpha(0.9)
    
    # Add title for legend
    ax2.text(0.5, 0.9, 'Occupational Groups', transform=ax2.transAxes, 
             ha='center', va='top', fontsize=12, fontweight='bold')
    
    # Add summary statistics
    all_values = []
    for group in selected_groups:
        group_data = filtered_data[filtered_data['Occupational group'] == group]
        if not group_data.empty:
            values = group_data['Indigenous_Pct'].dropna()
            all_values.extend(values)
    
    if all_values:
        avg_representation = np.mean(all_values)
        max_representation = np.max(all_values)
        min_representation = np.min(all_values)
        
        summary_text = f'SUMMARY:\nAverage: {avg_representation:.1f}%\nRange: {min_representation:.1f}% - {max_representation:.1f}%'
        
        ax2.text(0.5, 0.1, summary_text, transform=ax2.transAxes, 
                ha='center', va='bottom', fontsize=10, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.5", facecolor='lightblue', alpha=0.8))
    
    plt.tight_layout()
    plt.show()
    
    print("Indigenous Peoples chart with separate legend complete!")

if __name__ == "__main__":
    create_indigenous_peoples_chart()

