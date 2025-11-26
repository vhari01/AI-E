import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import re

# Set style for better visualizations
plt.style.use('default')
sns.set_palette("Set2")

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

def create_men_women_bar_chart(data, selected_groups):
    """Create super clear men vs women bar chart"""
    
    # Filter data for selected groups
    filtered_data = data[data['Occupational group'].isin(selected_groups)].copy()
    
    # Create figure
    fig, ax = plt.subplots(figsize=(18, 12))
    
    # Prepare data for grouped bar chart
    years = sorted(filtered_data['Year'].unique())
    x = np.arange(len(years))
    width = 0.12  # Width of bars
    
    # Completely different bright colors - no patterns or shading
    women_colors = ['#FF0000', '#00FF00', '#0000FF', '#FF8000', '#8000FF', '#00FFFF']  # Red, Green, Blue, Orange, Purple, Cyan
    men_colors = ['#FF6666', '#66FF66', '#6666FF', '#FFB366', '#B366FF', '#66FFFF']    # Lighter versions
    
    # Create bars for each occupational group
    for i, group in enumerate(selected_groups):
        group_data = filtered_data[filtered_data['Occupational group'] == group]
        
        # Get women and men percentages for each year
        women_pct = []
        men_pct = []
        
        for year in years:
            year_data = group_data[group_data['Year'] == year]
            if not year_data.empty:
                women_pct.append(year_data['Women_Pct'].iloc[0])
                men_pct.append(year_data['Men_Pct'].iloc[0])
            else:
                women_pct.append(0)
                men_pct.append(0)
        
        # Create bars
        group_full = group.split(':', 1)[1].strip() if ':' in group else group  # Full name for legend
        
        # Women bars - separate bars, not stacked
        ax.bar(x + i*width - width/4, women_pct, width/2, 
               label=f'{group_full} - Women', color=women_colors[i], alpha=1.0)
        
        # Men bars - separate bars, not stacked
        ax.bar(x + i*width + width/4, men_pct, width/2, 
               label=f'{group_full} - Men', color=men_colors[i], alpha=1.0)
    
    # Customize the chart
    ax.set_xlabel('Year', fontsize=16, fontweight='bold')
    ax.set_ylabel('Percentage (%)', fontsize=16, fontweight='bold')
    ax.set_title('Men vs Women Representation Across Occupational Groups (2019-2024)', 
                fontsize=18, fontweight='bold', pad=25)
    
    # Set x-axis
    ax.set_xticks(x + width * 2)  # Center the x-ticks
    ax.set_xticklabels(years, fontsize=14)
    
    # Add legend with better positioning
    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=11, ncol=1)
    
    # Add grid
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add percentage labels on bars - make them very clear
    for i, group in enumerate(selected_groups):
        group_data = filtered_data[filtered_data['Occupational group'] == group]
        for j, year in enumerate(years):
            year_data = group_data[group_data['Year'] == year]
            if not year_data.empty:
                women_pct = year_data['Women_Pct'].iloc[0]
                men_pct = year_data['Men_Pct'].iloc[0]
                
                # Add women percentage label - white text with black outline for visibility
                if women_pct > 0:
                    ax.text(x[j] + i*width - width/4, women_pct + 1, f'{women_pct:.1f}%', 
                           ha='center', va='bottom', fontsize=10, fontweight='bold',
                           color='white', bbox=dict(boxstyle="round,pad=0.3", facecolor='black', alpha=0.7))
                
                # Add men percentage label - white text with black outline for visibility
                if men_pct > 0:
                    ax.text(x[j] + i*width + width/4, men_pct + 1, f'{men_pct:.1f}%', 
                           ha='center', va='bottom', fontsize=10, fontweight='bold',
                           color='white', bbox=dict(boxstyle="round,pad=0.3", facecolor='black', alpha=0.7))
    
    # Set y-axis limit to accommodate labels
    ax.set_ylim(0, 105)
    
    plt.tight_layout()
    plt.show()

def create_diversity_metrics_chart(data, selected_groups):
    """Create separate bar charts for other diversity metrics"""
    
    filtered_data = data[data['Occupational group'].isin(selected_groups)].copy()
    
    # Create subplots for different diversity metrics
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Diversity Metrics Across Occupational Groups (2019-2024)', 
                 fontsize=16, fontweight='bold')
    
    metrics = [
        ('Indigenous_Pct', 'Indigenous Peoples (%)', axes[0, 0]),
        ('PwD_Pct', 'Persons with Disabilities (%)', axes[0, 1]),
        ('Visible_Minorities_Pct', 'Visible Minorities (%)', axes[1, 0])
    ]
    
    years = sorted(filtered_data['Year'].unique())
    x = np.arange(len(years))
    width = 0.15
    # Use the same bright, distinct colors
    colors = ['#FF0000', '#00FF00', '#0000FF', '#FF8000', '#8000FF', '#00FFFF']  # Red, Green, Blue, Orange, Purple, Cyan
    
    for metric, title, ax in metrics:
        for i, group in enumerate(selected_groups):
            group_data = filtered_data[filtered_data['Occupational group'] == group]
            
            values = []
            for year in years:
                year_data = group_data[group_data['Year'] == year]
                if not year_data.empty:
                    values.append(year_data[metric].iloc[0])
                else:
                    values.append(0)
            
            group_full = group.split(':', 1)[1].strip() if ':' in group else group
            ax.bar(x + i*width, values, width, 
                   label=group_full, color=colors[i], alpha=0.8)
        
        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.set_xlabel('Year')
        ax.set_ylabel('Percentage (%)')
        ax.set_xticks(x + width * 2)
        ax.set_xticklabels(years)
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars - make them very clear
        for i, group in enumerate(selected_groups):
            group_data = filtered_data[filtered_data['Occupational group'] == group]
            for j, year in enumerate(years):
                year_data = group_data[group_data['Year'] == year]
                if not year_data.empty:
                    value = year_data[metric].iloc[0]
                    if value > 0:
                        ax.text(x[j] + i*width, value + 0.2, f'{value:.1f}%', 
                               ha='center', va='bottom', fontsize=9, fontweight='bold',
                               color='white', bbox=dict(boxstyle="round,pad=0.2", facecolor='black', alpha=0.8))
    
    # Remove the last empty subplot
    axes[1, 1].remove()
    
    plt.tight_layout()
    plt.show()

def create_summary_table(data, selected_groups):
    """Create a summary table showing key statistics"""
    
    print("\n" + "="*100)
    print("SUMMARY TABLE - DIVERSITY METRICS BY OCCUPATIONAL GROUP")
    print("="*100)
    
    # Create summary dataframe
    summary_data = []
    
    for group in selected_groups:
        group_data = data[data['Occupational group'] == group]
        
        row = {
            'Occupational Group': group.split(':')[0],
            'Women (Avg %)': f"{group_data['Women_Pct'].mean():.1f}",
            'Men (Avg %)': f"{group_data['Men_Pct'].mean():.1f}",
            'Indigenous (Avg %)': f"{group_data['Indigenous_Pct'].mean():.1f}",
            'PwD (Avg %)': f"{group_data['PwD_Pct'].mean():.1f}",
            'Visible Minorities (Avg %)': f"{group_data['Visible_Minorities_Pct'].mean():.1f}",
            'Total Employees (Avg)': f"{group_data['Total_Employees'].mean():,.0f}"
        }
        summary_data.append(row)
    
    summary_df = pd.DataFrame(summary_data)
    print(summary_df.to_string(index=False))
    
    return summary_df

def main():
    """Main function to run the easy-to-understand analysis"""
    print("Loading and cleaning data...")
    data = load_and_clean_data()
    
    # Select 6 diverse occupational groups
    selected_groups = [
        'EC: Economics and Social Science Services',
        'IT: Information Technology',
        'PA: Program and Administrative Services',
        'SV: Operational Services',
        'EB: Education and Library Science',
        'TC: Technical Services'
    ]
    
    print(f"\nSelected groups: {[g.split(':')[0] for g in selected_groups]}")
    
    print("\nCreating Men vs Women bar chart...")
    create_men_women_bar_chart(data, selected_groups)
    
    print("\nCreating diversity metrics charts...")
    create_diversity_metrics_chart(data, selected_groups)
    
    print("\nGenerating summary table...")
    summary_df = create_summary_table(data, selected_groups)
    
    # Save summary
    summary_df.to_csv('diversity_summary.csv', index=False)
    print(f"\nSummary saved to 'diversity_summary.csv'")
    print("\nAnalysis complete! Check the charts above for easy-to-understand visualizations.")

if __name__ == "__main__":
    main()
