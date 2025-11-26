import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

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

def load_employee_numbers_data():
    """Load and clean the employee numbers data from the original CSV files"""
    print("Loading employee numbers data...")
    
    folder_path = r"C:\Users\Vaibh\OneDrive\Desktop\DATATHON"
    years = range(2019, 2025)
    all_data = []
    
    for year in years:
        file_path = os.path.join(folder_path, f"{year}.csv")
        if os.path.exists(file_path):
            print(f"Loading {year}.csv...")
            df = pd.read_csv(file_path, encoding='latin1')
            
            # Clean the data
            df = df[df['Occupational group'].notna()]
            
            # Clean numeric columns for actual numbers
            df['Total_Employees'] = clean_numeric_data(df.iloc[:, 1])  # Total employees
            df['Women_Number'] = clean_numeric_data(df.iloc[:, 2])      # Women count
            df['Men_Number'] = clean_numeric_data(df.iloc[:, 4])        # Men count
            
            # Add Year column
            df['Year'] = year
            
            # Remove outliers and small groups
            df = df[df['Total_Employees'] >= 50]
            df = df[~((df['Women_Number'] == 0) & (df['Men_Number'] == 0))]
            
            all_data.append(df)
    
    return pd.concat(all_data, ignore_index=True)

def create_gender_numbers_heatmap():
    """Create heatmaps showing actual numbers of women and men by occupation"""
    
    # Load data
    data = load_employee_numbers_data()
    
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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))
    
    # Prepare data for heatmaps
    years = [2019, 2020, 2021, 2022, 2023]
    
    # Create women numbers heatmap
    women_data = []
    men_data = []
    
    for occupation in target_occupations:
        occ_data = filtered_data[filtered_data['Occupational group'] == occupation]
        women_row = []
        men_row = []
        
        for year in years:
            year_data = occ_data[occ_data['Year'] == year]
            if not year_data.empty:
                women_count = year_data['Women_Number'].iloc[0]
                men_count = year_data['Men_Number'].iloc[0]
                women_row.append(women_count if not np.isnan(women_count) else 0)
                men_row.append(men_count if not np.isnan(men_count) else 0)
            else:
                women_row.append(0)
                men_row.append(0)
        
        women_data.append(women_row)
        men_data.append(men_row)
    
    # Create DataFrames for heatmaps
    women_df = pd.DataFrame(women_data, 
                           index=[name.split(':')[0] for name in target_occupations],
                           columns=years)
    
    men_df = pd.DataFrame(men_data, 
                         index=[name.split(':')[0] for name in target_occupations],
                         columns=years)
    
    # Women heatmap
    sns.heatmap(women_df, 
                annot=True, 
                fmt='.0f',  # No decimal places for counts
                cmap='Reds', 
                ax=ax1, 
                cbar_kws={'label': 'Number of Women Employees', 'shrink': 0.8},
                linewidths=1, 
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 10, 'fontweight': 'bold'})
    
    ax1.set_title('WOMEN EMPLOYEES BY OCCUPATION (2019-2023)\nActual Numbers of Female Workers', 
                  fontsize=14, fontweight='bold', pad=20, color='#2C3E50')
    ax1.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Occupational Category', fontsize=12, fontweight='bold')
    
    # Men heatmap
    sns.heatmap(men_df, 
                annot=True, 
                fmt='.0f',  # No decimal places for counts
                cmap='Blues', 
                ax=ax2, 
                cbar_kws={'label': 'Number of Men Employees', 'shrink': 0.8},
                linewidths=1, 
                linecolor='white',
                square=True,
                annot_kws={'fontsize': 10, 'fontweight': 'bold'})
    
    ax2.set_title('MEN EMPLOYEES BY OCCUPATION (2019-2023)\nActual Numbers of Male Workers', 
                  fontsize=14, fontweight='bold', pad=20, color='#2C3E50')
    ax2.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Occupational Category', fontsize=12, fontweight='bold')
    
    # Add reference lines
    for ax in [ax1, ax2]:
        for i in range(len(years) + 1):
            ax.axvline(x=i, color='white', linewidth=2)
        for i in range(len(target_occupations) + 1):
            ax.axhline(y=i, color='white', linewidth=2)
    
    # Add summary statistics
    all_women = women_df.values.flatten()
    all_men = men_df.values.flatten()
    
    women_total = np.sum(all_women)
    men_total = np.sum(all_men)
    total_employees = women_total + men_total
    
    # Create summary text
    summary_text = f'EMPLOYEE SUMMARY:\nTotal Women: {women_total:,.0f}\nTotal Men: {men_total:,.0f}\nTotal Employees: {total_employees:,.0f}\nWomen %: {women_total/total_employees*100:.1f}%\nMen %: {men_total/total_employees*100:.1f}%'
    
    fig.text(0.5, 0.02, summary_text, ha='center', fontsize=12, fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.8", facecolor='lightgreen', alpha=0.9,
                     edgecolor='#27AE60', linewidth=2))
    
    # Main title
    fig.suptitle('GENDER EMPLOYMENT NUMBERS BY OCCUPATIONAL CATEGORY (2019-2023)', 
                 fontsize=16, fontweight='bold', y=0.95)
    
    plt.tight_layout()
    plt.show()
    
    print("Gender numbers heatmap visualization complete!")

if __name__ == "__main__":
    import os
    create_gender_numbers_heatmap()
