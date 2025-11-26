import pandas as pd
import os

folder_path = r"C:\Users\Vaibh\OneDrive\Desktop\DATATHON"
years = range(2019, 2025)
dfs = []

for year in years:
    file = os.path.join(folder_path, f"{year}.csv")
    df = pd.read_csv(file, encoding='latin1')

    # Keep only rows with valid Occupation
    df = df[df['Occupational group'].notna()]

    # Convert numeric columns safely, ignore "table 2022 note*" and other non-numeric
    numeric_cols = [1, 3, 5, 7, 9, 11]  # adjust based on your CSV column layout

    for col in numeric_cols:
        df.iloc[:, col] = pd.to_numeric(df.iloc[:, col].astype(str).str.replace(',', '')
                                        .str.replace(r'table.*', '', regex=True), errors='coerce')

    # Add Year column
    df['Year'] = year

    dfs.append(df)

# Combine all years
data = pd.concat(dfs, ignore_index=True)

# Example: check IT group
it_data = data[data['Occupational group'].str.contains("IT: Information Technology", na=False)]
print(it_data[['Occupational group', 'Women', 'Men', 'Indigenous', 'PwD', 'Year']])
