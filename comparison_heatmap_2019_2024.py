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

def load_comparison_data():
    """Load and clean data for 2019 and 2024 comparison"""
    print("Loading 2019 and 2024 comparison data...")
    
    folder_path = r"C:\Users\Vaibh\OneDrive\Desktop\DATATHON"
    comparison_data = []
    
    for year in [2019, 2024]:
        file_path = os.path.join(folder_path, f"{year}.csv")
        if os.path.exists(file_path):
            print(f"Loading {year}.csv...")
            df = pd.read_csv(file_path, encoding='latin1')
            
            # Clean the data
            df = df[df['Occupational group'].notna()]
            
            # Clean numeric columns
            df['Total_Employees'] = clean_numeric_data(df.iloc[:, 1])
            df['Women_Number'] = clean_numeric_data(df.iloc[:, 2])
            df['Men_Number'] = clean_numeric_data(df.iloc[:, 4])
            df['Women_Pct'] = clean_numeric_data(df.iloc[:, 3])
            df['Men_Pct'] = clean_numeric_data(df.iloc[:, 5])
            
            # Add Year column
            df['Year'] = year
            
            # Remove outliers and small groups
            df = df[df['Total_Employees'] >= 50]
            df = df[~((df['Women_Number'] == 0) & (df['Men_Number'] == 0))]
            
            comparison_data.append(df)
    
    return pd.concat(comparison_data, ignore_index=True)

def create_2019_2024_comparison_heatmap():
    """Create heatmaps comparing 2019 vs 2024 data"""
    
    # Load data
    data = load_comparison_data()
    
    # Filter for the 6 specified occupational categories
    target_occupations = [
        'EC: Economics and Social Science Services',
        'IT: Information Technology',
        'PA: Program and Administrative Services',
        'SV: Operational Services',
        'EB: Education and Library Science',
        'TC: Technical Services'
    ]
    
    # Filter data for target occupations
    filtered_data = data[data['Occupational group'].isin(target_occupations)].copy()
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(20, 16))
    fig.suptitle('2019 vs 2024 COMPARISON: OCCUPATIONAL GENDER ANALYSIS', 
                 fontsize=18, fontweight='bold', y=0.95)
    
    # Prepare data for each heatmap
    years = [2019, 2024]
    
    # 1. Women Numbers Comparison
    women_2019 = []
    women_2024 = []
    men_2019 = []
    men_2024 = []
    women_pct_2019 = []
    women_pct_2024 = []
    men_pct_2019 = []
    men_pct_2024 = []
    
    for occupation in target_occupations:
        occ_data = filtered_data[filtered_data['Occupational group'] == occupation]
        
        # 2019 data
        data_2019 = occ_data[occ_data['Year'] == 2019]
        if not data_2019.empty:
            women_2019.append(data_2019['Women_Number'].iloc[0] if not np.isnan(data_2019['Women_Number'].iloc[0]) else 0)
            men_2019.append(data_2019['Men_Number'].iloc[0] if not np.isnan(data_2019['Men_Number'].iloc[0]) else 0)
            women_pct_2019.append(data_2019['Women_Pct'].iloc[0] if not np.isnan(data_2019['Women_Pct'].iloc[0]) else 0)
            men_pct_2019.append(data_2019['Men_Pct'].iloc[0] if not np.isnan(data_2019['Men_Pct'].iloc[0]) else 0)
        else:
            women_2019.append(0)
            men_2019.append(0)
            women_pct_2019.append(0)
            men_pct_2019.append(0)
        
        # 2024 data
        data_2024 = occ_data[occ_data['Year'] == 2024]
        if not data_2024.empty:
            women_2024.append(data_2024['Women_Number'].iloc[0] if not np.isnan(data_2024['Women_Number'].iloc[0]) else 0)
            men_2024.append(data_2024['Men_Number'].iloc[0] if not np.isnan(data_2024['Men_Number'].iloc[0]) else 0)
            women_pct_2024.append(data_2024['Women_Pct'].iloc[0] if not np.isnan(data_2024['Women_Pct'].iloc[0]) else 0)
            men_pct_2024.append(data_2024['Men_Pct'].iloc[0] if not np.isnan(data_2024['Men_Pct'].iloc[0]) else 0)
        else:
            women_2024.append(0)
            men_2024.append(0)
            women_pct_2024.append(0)
            men_pct_2024.append(0)
    
    # Create DataFrames
    women_numbers_df = pd.DataFrame([women_2019, women_2024], 
                                   index=['2019', '2024'],
                                   columns=[name.split(':')[0] for name in target_occupations])
    
    men_numbers_df = pd.DataFrame([men_2019, men_2024], 
                                 index=['2019', '2024'],
                                 columns=[name.split(':')[0] for name in target_occupations])
    
    women_pct_df = pd.DataFrame([women_pct_2019, women_pct_2024], 
                               index=['2019', '2024'],
                               columns=[name.split(':')[0] for name in target_occupations])
    
    men_pct_df = pd.DataFrame([men_pct_2019, men_pct_2024], 
                             index=['2019', '2024'],
                             columns=[name.split(':')[0] for name in target_occupations])
    
    # 1. Women Numbers Heatmap
    sns.heatmap(women_numbers_df, 
                annot=True, 
                fmt='.0f', 
                cmap='Reds', 
                ax=axes[0, 0], 
                cbar_kws={'label': 'Number of Women', 'shrink': 0.8},
                linewidths=1, 
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 10, 'fontweight': 'bold'})
    
    axes[0, 0].set_title('WOMEN EMPLOYEES: 2019 vs 2024\nActual Numbers', 
                        fontsize=12, fontweight='bold', pad=15)
    axes[0, 0].set_xlabel('Occupational Category', fontsize=10, fontweight='bold')
    axes[0, 0].set_ylabel('Year', fontsize=10, fontweight='bold')
    
    # 2. Men Numbers Heatmap
    sns.heatmap(men_numbers_df, 
                annot=True, 
                fmt='.0f', 
                cmap='Blues', 
                ax=axes[0, 1], 
                cbar_kws={'label': 'Number of Men', 'shrink': 0.8},
                linewidths=1, 
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 10, 'fontweight': 'bold'})
    
    axes[0, 1].set_title('MEN EMPLOYEES: 2019 vs 2024\nActual Numbers', 
                        fontsize=12, fontweight='bold', pad=15)
    axes[0, 1].set_xlabel('Occupational Category', fontsize=10, fontweight='bold')
    axes[0, 1].set_ylabel('Year', fontsize=10, fontweight='bold')
    
    # 3. Women Percentage Heatmap
    sns.heatmap(women_pct_df, 
                annot=True, 
                fmt='.1f', 
                cmap='RdYlGn_r', 
                ax=axes[1, 0], 
                cbar_kws={'label': 'Women %', 'shrink': 0.8},
                linewidths=1, 
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 10, 'fontweight': 'bold'})
    
    axes[1, 0].set_title('WOMEN PERCENTAGE: 2019 vs 2024\nRepresentation Levels', 
                        fontsize=12, fontweight='bold', pad=15)
    axes[1, 0].set_xlabel('Occupational Category', fontsize=10, fontweight='bold')
    axes[1, 0].set_ylabel('Year', fontsize=10, fontweight='bold')
    
    # 4. Men Percentage Heatmap
    sns.heatmap(men_pct_df, 
                annot=True, 
                fmt='.1f', 
                cmap='RdYlGn', 
                ax=axes[1, 1], 
                cbar_kws={'label': 'Men %', 'shrink': 0.8},
                linewidths=1, 
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 10, 'fontweight': 'bold'})
    
    axes[1, 1].set_title('MEN PERCENTAGE: 2019 vs 2024\nRepresentation Levels', 
                        fontsize=12, fontweight='bold', pad=15)
    axes[1, 1].set_xlabel('Occupational Category', fontsize=10, fontweight='bold')
    axes[1, 1].set_ylabel('Year', fontsize=10, fontweight='bold')
    
    # Add reference lines
    for ax in axes.flat:
        for i in range(len(target_occupations) + 1):
            ax.axvline(x=i, color='white', linewidth=2)
        for i in range(3):  # 2019, 2024, and one extra
            ax.axhline(y=i, color='white', linewidth=2)
    
    # Calculate and display summary statistics
    total_women_2019 = sum(women_2019)
    total_women_2024 = sum(women_2024)
    total_men_2019 = sum(men_2019)
    total_men_2024 = sum(men_2024)
    
    women_change = ((total_women_2024 - total_women_2019) / total_women_2019 * 100) if total_women_2019 > 0 else 0
    men_change = ((total_men_2024 - total_men_2019) / total_men_2019 * 100) if total_men_2019 > 0 else 0
    
    summary_text = f'CHANGE SUMMARY (2019→2024):\nWomen: {total_women_2019:,.0f} → {total_women_2024:,.0f} ({women_change:+.1f}%)\nMen: {total_men_2019:,.0f} → {total_men_2024:,.0f} ({men_change:+.1f}%)\nTotal: {total_women_2019 + total_men_2019:,.0f} → {total_women_2024 + total_men_2024:,.0f}'
    
    fig.text(0.5, 0.02, summary_text, ha='center', fontsize=12, fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.8", facecolor='lightyellow', alpha=0.9,
                     edgecolor='#F39C12', linewidth=2))
    
    plt.tight_layout()
    plt.show()
    
    print("2019 vs 2024 comparison heatmap visualization complete!")

if __name__ == "__main__":
    create_2019_2024_comparison_heatmap()
