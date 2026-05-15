import pandas as pd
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
