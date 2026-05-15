import json
import os

# --- 1. Python Code for generating data ---
data_gen_code = """import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

print("Generating mock data...")
np.random.seed(42)
random.seed(42)

# Generate Customers
num_customers = 500
regions = ['North', 'South', 'East', 'West']
genders = ['Male', 'Female', 'Other']

customers_data = {
    'customer_id': range(1, num_customers + 1),
    'customer_name': [f'Customer_{i}' for i in range(1, num_customers + 1)],
    'region': np.random.choice(regions, num_customers),
    'gender': np.random.choice(genders, num_customers, p=[0.48, 0.48, 0.04])
}
customers_df = pd.DataFrame(customers_data)
customers_df.to_csv('customers.csv', index=False)

# Generate Products
num_products = 50
categories = ['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Toys']

products_data = {
    'product_id': range(1, num_products + 1),
    'product_name': [f'Product_{i}' for i in range(1, num_products + 1)],
    'category': np.random.choice(categories, num_products),
    'price': np.round(np.random.uniform(10.0, 500.0, num_products), 2)
}
products_df = pd.DataFrame(products_data)
products_df.to_csv('products.csv', index=False)

# Generate Sales
num_sales = 5000
start_date = datetime(2023, 1, 1)
end_date = datetime(2023, 12, 31)
date_range = (end_date - start_date).days

sales_dates = [start_date + timedelta(days=random.randint(0, date_range)) for _ in range(num_sales)]
sales_product_ids = np.random.choice(products_df['product_id'], num_sales)
sales_quantities = np.random.randint(1, 10, num_sales)

sales_amounts = []
for p_id, qty in zip(sales_product_ids, sales_quantities):
    price = products_df[products_df['product_id'] == p_id]['price'].values[0]
    sales_amounts.append(round(price * qty, 2))

sales_data = {
    'sale_id': range(1, num_sales + 1),
    'customer_id': np.random.choice(customers_df['customer_id'], num_sales),
    'product_id': sales_product_ids,
    'quantity': sales_quantities,
    'sales_amount': sales_amounts,
    'sale_date': [d.strftime('%Y-%m-%d') for d in sales_dates]
}
sales_df = pd.DataFrame(sales_data)

# Add duplicates & missing values for Pandas cleaning requirement
duplicates = sales_df.sample(50, random_state=42)
sales_df = pd.concat([sales_df, duplicates])

for col in ['sales_amount', 'quantity']:
    null_indices = np.random.choice(sales_df.index, 20, replace=False)
    sales_df.loc[null_indices, col] = np.nan

sales_df = sales_df.sample(frac=1).reset_index(drop=True)
sales_df['sale_id'] = range(1, len(sales_df) + 1)
sales_df.to_csv('sales.csv', index=False)
print("Mock data generated successfully: customers.csv, products.csv, sales.csv")
"""

with open('generate_data.py', 'w') as f:
    f.write(data_gen_code)


# --- 2. Build Notebook ---
def new_markdown_cell(source):
    return {"cell_type": "markdown", "metadata": {}, "source": [s + "\n" for s in source.split('\n')]}

def new_code_cell(source):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [s + "\n" for s in source.split('\n')]}

cells = [
    new_markdown_cell("# Sales Analysis System Using SQL, Pandas, and NumPy\n\nThis notebook meets the requirements of the Product Requirements Document (PRD)."),
    new_markdown_cell("## 1. Import Libraries"),
    new_code_cell("import pandas as pd\nimport numpy as np\nimport sqlite3\nimport matplotlib.pyplot as plt\nimport seaborn as sns\nimport warnings\n\nwarnings.filterwarnings('ignore')\nsns.set_theme(style='whitegrid')"),
    new_markdown_cell("## 2. Load and Clean Data (Pandas)"),
    new_code_cell("# Load datasets\ncustomers_df = pd.read_csv('customers.csv')\nproducts_df = pd.read_csv('products.csv')\nsales_df = pd.read_csv('sales.csv')"),
    new_code_cell("# Data Cleaning: Remove duplicates\ninitial_len = len(sales_df)\nsales_df.drop_duplicates(inplace=True)\nprint(f'Removed {initial_len - len(sales_df)} duplicate rows.')"),
    new_code_cell("# Data Cleaning: Handle missing values\n# Fill missing quantities with median\nmedian_qty = sales_df['quantity'].median()\nsales_df['quantity'].fillna(median_qty, inplace=True)\n\n# We drop rows where sales_amount is missing to maintain data integrity\nsales_df.dropna(subset=['sales_amount'], inplace=True)\nprint(f'Remaining records after dropping missing sales amounts: {len(sales_df)}')"),
    new_code_cell("# Data Cleaning: Convert date format\nsales_df['sale_date'] = pd.to_datetime(sales_df['sale_date'])\nprint(\"\\nData Types:\")\nprint(sales_df.dtypes)"),
    new_markdown_cell("## 3. Database Setup (SQL)"),
    new_code_cell("conn = sqlite3.connect('sales_system.db')\ncursor = conn.cursor()"),
    new_code_cell("# Create tables\ncursor.execute('''\nCREATE TABLE IF NOT EXISTS customers (\n    customer_id INT PRIMARY KEY,\n    customer_name TEXT,\n    region TEXT,\n    gender TEXT\n)\n''')\n\ncursor.execute('''\nCREATE TABLE IF NOT EXISTS products (\n    product_id INT PRIMARY KEY,\n    product_name TEXT,\n    category TEXT,\n    price REAL\n)\n''')\n\ncursor.execute('''\nCREATE TABLE IF NOT EXISTS sales (\n    sale_id INT PRIMARY KEY,\n    customer_id INT,\n    product_id INT,\n    quantity INT,\n    sales_amount REAL,\n    sale_date DATE\n)\n''')\nconn.commit()"),
    new_code_cell("# Insert data into SQL\ncustomers_df.to_sql('customers', conn, if_exists='replace', index=False)\nproducts_df.to_sql('products', conn, if_exists='replace', index=False)\nsales_df.to_sql('sales', conn, if_exists='replace', index=False)\nprint('Data loaded into SQLite database successfully.')"),
    new_markdown_cell("## 4. Analysis via SQL"),
    new_code_cell("# Total Sales Query\ntotal_sales_query = '''\nSELECT SUM(sales_amount) AS total_sales\nFROM sales;\n'''\ntotal_sales_df = pd.read_sql(total_sales_query, conn)\nprint(f\"Total Sales Revenue: ${total_sales_df['total_sales'].iloc[0]:,.2f}\")"),
    new_code_cell("# Top Selling Products\ntop_products_query = '''\nSELECT p.product_name, SUM(s.quantity) AS total_quantity\nFROM sales s\nJOIN products p ON s.product_id = p.product_id\nGROUP BY p.product_id\nORDER BY total_quantity DESC\nLIMIT 5;\n'''\ntop_products_df = pd.read_sql(top_products_query, conn)\nprint(\"\\nTop 5 Selling Products:\")\ndisplay(top_products_df)"),
    new_markdown_cell("## 5. Numerical Analysis (NumPy)"),
    new_code_cell("sales_amounts = sales_df['sales_amount'].values\n\nmean_sales = np.mean(sales_amounts)\nstd_sales = np.std(sales_amounts)\nmax_sale = np.max(sales_amounts)\nmin_sale = np.min(sales_amounts)\n\nprint(f'Mean Sale Amount: ${mean_sales:.2f}')\nprint(f'Standard Deviation: ${std_sales:.2f}')\nprint(f'Max Sale Amount: ${max_sale:.2f}')\nprint(f'Min Sale Amount: ${min_sale:.2f}')"),
    new_markdown_cell("## 6. Visualizations & Reports"),
    new_code_cell("# Prepare merged dataframe for visualization\nmerged_df = sales_df.merge(products_df, on='product_id').merge(customers_df, on='customer_id')\nmerged_df['month'] = merged_df['sale_date'].dt.to_period('M')"),
    new_code_cell("# 1. Monthly Revenue Report (Line Chart)\nmonthly_sales = merged_df.groupby('month')['sales_amount'].sum().reset_index()\nmonthly_sales['month'] = monthly_sales['month'].astype(str)\n\nplt.figure(figsize=(10, 5))\nsns.lineplot(data=monthly_sales, x='month', y='sales_amount', marker='o')\nplt.title('Monthly Revenue Report')\nplt.xticks(rotation=45)\nplt.xlabel('Month')\nplt.ylabel('Revenue ($)')\nplt.tight_layout()\nplt.show()"),
    new_code_cell("# 2. Regional Sales Report (Pie Chart)\nregional_sales = merged_df.groupby('region')['sales_amount'].sum()\n\nplt.figure(figsize=(7, 7))\nplt.pie(regional_sales, labels=regional_sales.index, autopct='%1.1f%%', startangle=140, colors=sns.color_palette('pastel'))\nplt.title('Sales Distribution by Region')\nplt.show()"),
    new_code_cell("# 3. Product Performance by Category (Bar Chart)\ncategory_sales = merged_df.groupby('category')['sales_amount'].sum().sort_values(ascending=False).reset_index()\n\nplt.figure(figsize=(10, 5))\nsns.barplot(data=category_sales, x='category', y='sales_amount', palette='viridis')\nplt.title('Total Sales by Product Category')\nplt.xlabel('Category')\nplt.ylabel('Sales ($)')\nplt.show()"),
    new_code_cell("# 4. Correlation Heatmap (Heatmap)\nnumeric_cols = merged_df[['quantity', 'sales_amount', 'price']]\ncorr_matrix = numeric_cols.corr()\n\nplt.figure(figsize=(6, 5))\nsns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt='.2f')\nplt.title('Correlation Heatmap')\nplt.show()"),
    new_code_cell("conn.close()")
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.8.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

with open('sales_analysis.ipynb', 'w') as f:
    json.dump(notebook, f, indent=2)

print("Notebook generated successfully: sales_analysis.ipynb")
