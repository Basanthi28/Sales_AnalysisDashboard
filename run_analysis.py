import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import warnings

warnings.filterwarnings('ignore')
sns.set_theme(style='whitegrid')

print("--- 2. Load and Clean Data (Pandas) ---")
customers_df = pd.read_csv('customers.csv')
products_df = pd.read_csv('products.csv')
sales_df = pd.read_csv('sales.csv')

initial_len = len(sales_df)
sales_df.drop_duplicates(inplace=True)
print(f'Removed {initial_len - len(sales_df)} duplicate rows.')

median_qty = sales_df['quantity'].median()
sales_df['quantity'].fillna(median_qty, inplace=True)
sales_df.dropna(subset=['sales_amount'], inplace=True)
print(f'Remaining records after dropping missing sales amounts: {len(sales_df)}')

sales_df['sale_date'] = pd.to_datetime(sales_df['sale_date'])
print("\nData Types:")
print(sales_df.dtypes)

print("\n--- 3. Database Setup (SQL) ---")
conn = sqlite3.connect('sales_system.db')
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS customers (customer_id INT PRIMARY KEY, customer_name TEXT, region TEXT, gender TEXT)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS products (product_id INT PRIMARY KEY, product_name TEXT, category TEXT, price REAL)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS sales (sale_id INT PRIMARY KEY, customer_id INT, product_id INT, quantity INT, sales_amount REAL, sale_date DATE)''')
conn.commit()

customers_df.to_sql('customers', conn, if_exists='replace', index=False)
products_df.to_sql('products', conn, if_exists='replace', index=False)
sales_df.to_sql('sales', conn, if_exists='replace', index=False)
print('Data loaded into SQLite database successfully.')

print("\n--- 4. Analysis via SQL ---")
total_sales_query = "SELECT SUM(sales_amount) AS total_sales FROM sales;"
total_sales_df = pd.read_sql(total_sales_query, conn)
print(f"Total Sales Revenue: ${total_sales_df['total_sales'].iloc[0]:,.2f}")

top_products_query = '''
SELECT p.product_name, SUM(s.quantity) AS total_quantity 
FROM sales s 
JOIN products p ON s.product_id = p.product_id 
GROUP BY p.product_id 
ORDER BY total_quantity DESC 
LIMIT 5;
'''
top_products_df = pd.read_sql(top_products_query, conn)
print("\nTop 5 Selling Products:")
print(top_products_df.to_string(index=False))

print("\n--- 5. Numerical Analysis (NumPy) ---")
sales_amounts = sales_df['sales_amount'].values
print(f'Mean Sale Amount: ${np.mean(sales_amounts):.2f}')
print(f'Standard Deviation: ${np.std(sales_amounts):.2f}')
print(f'Max Sale Amount: ${np.max(sales_amounts):.2f}')
print(f'Min Sale Amount: ${np.min(sales_amounts):.2f}')

print("\n--- 6. Visualizations & Reports ---")
merged_df = sales_df.merge(products_df, on='product_id').merge(customers_df, on='customer_id')
merged_df['month'] = merged_df['sale_date'].dt.to_period('M')

# 1. Monthly Revenue
monthly_sales = merged_df.groupby('month')['sales_amount'].sum().reset_index()
monthly_sales['month'] = monthly_sales['month'].astype(str)
plt.figure(figsize=(10, 5))
sns.lineplot(data=monthly_sales, x='month', y='sales_amount', marker='o')
plt.title('Monthly Revenue Report')
plt.xticks(rotation=45)
plt.xlabel('Month')
plt.ylabel('Revenue ($)')
plt.tight_layout()
plt.savefig('monthly_revenue.png')
print("Saved monthly_revenue.png")
plt.close()

# 2. Regional Sales
regional_sales = merged_df.groupby('region')['sales_amount'].sum()
plt.figure(figsize=(7, 7))
plt.pie(regional_sales, labels=regional_sales.index, autopct='%1.1f%%', startangle=140, colors=sns.color_palette('pastel'))
plt.title('Sales Distribution by Region')
plt.savefig('regional_sales.png')
print("Saved regional_sales.png")
plt.close()

# 3. Product Performance
category_sales = merged_df.groupby('category')['sales_amount'].sum().sort_values(ascending=False).reset_index()
plt.figure(figsize=(10, 5))
sns.barplot(data=category_sales, x='category', y='sales_amount', palette='viridis')
plt.title('Total Sales by Product Category')
plt.xlabel('Category')
plt.ylabel('Sales ($)')
plt.savefig('product_performance.png')
print("Saved product_performance.png")
plt.close()

# 4. Correlation Heatmap
numeric_cols = merged_df[['quantity', 'sales_amount', 'price']]
corr_matrix = numeric_cols.corr()
plt.figure(figsize=(6, 5))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt='.2f')
plt.title('Correlation Heatmap')
plt.savefig('correlation_heatmap.png')
print("Saved correlation_heatmap.png")
plt.close()

conn.close()
print("\nAnalysis complete!")
