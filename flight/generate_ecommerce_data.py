import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

# Initialize Faker
fake = Faker()
Faker.seed(42)  # For reproducible results
np.random.seed(42)
random.seed(42)

def generate_suppliers(num_suppliers=50):
    """Generate suppliers data"""
    suppliers = []
    
    for i in range(1, num_suppliers + 1):
        supplier = {
            'supplier_id': i,
            'supplier_name': fake.company(),
            'contact_email': fake.company_email(),
            'phone': fake.phone_number(),
            'address': fake.address().replace('\n', ', '),
            'country': fake.country()
        }
        suppliers.append(supplier)
    
    return pd.DataFrame(suppliers)

def generate_customers(num_customers=1000):
    """Generate customers data"""
    customers = []
    
    for i in range(1, num_customers + 1):
        # Generate registration date within last 2 years
        start_date = datetime.now() - timedelta(days=730)
        end_date = datetime.now()
        reg_date = fake.date_between(start_date=start_date, end_date=end_date)
        
        customer = {
            'customer_id': i,
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': fake.unique.email(),
            'phone': fake.phone_number(),
            'date_registered': reg_date,
            'city': fake.city(),
            'state': fake.state(),
            'country': fake.country()
        }
        customers.append(customer)
    
    return pd.DataFrame(customers)

def generate_products(num_products=500, num_suppliers=50):
    """Generate products data"""
    categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports']
    
    # Price ranges by category
    price_ranges = {
        'Electronics': (50, 2000),
        'Clothing': (15, 300),
        'Books': (5, 50),
        'Home & Garden': (10, 500),
        'Sports': (20, 800)
    }
    
    products = []
    
    for i in range(1, num_products + 1):
        category = random.choice(categories)
        min_price, max_price = price_ranges[category]
        
        # Generate date added within last 2 years
        start_date = datetime.now() - timedelta(days=730)
        end_date = datetime.now()
        date_added = fake.date_between(start_date=start_date, end_date=end_date)
        
        product = {
            'product_id': i,
            'product_name': fake.catch_phrase() + f" {category[:-1] if category.endswith('s') else category}",
            'category': category,
            'price': round(random.uniform(min_price, max_price), 2),
            'stock_quantity': random.randint(0, 1000),
            'supplier_id': random.randint(1, num_suppliers),
            'date_added': date_added
        }
        products.append(product)
    
    return pd.DataFrame(products)

def generate_orders(num_orders=2000, num_customers=1000):
    """Generate orders data"""
    statuses = ['pending', 'shipped', 'delivered', 'cancelled']
    status_weights = [0.1, 0.2, 0.6, 0.1]  # Most orders are delivered
    
    orders = []
    
    for i in range(1, num_orders + 1):
        # Generate order date within last 2 years
        start_date = datetime.now() - timedelta(days=730)
        end_date = datetime.now()
        order_date = fake.date_between(start_date=start_date, end_date=end_date)
        
        order = {
            'order_id': i,
            'customer_id': random.randint(1, num_customers),
            'order_date': order_date,
            'total_amount': 0,  # Will be calculated after order_items
            'status': random.choices(statuses, weights=status_weights)[0],
            'shipping_address': fake.address().replace('\n', ', ')
        }
        orders.append(order)
    
    return pd.DataFrame(orders)

def generate_order_items(num_order_items=5000, num_orders=2000, num_products=500, products_df=None):
    """Generate order items data"""
    order_items = []
    order_totals = {}  # Track total amount per order
    
    for i in range(1, num_order_items + 1):
        order_id = random.randint(1, num_orders)
        product_id = random.randint(1, num_products)
        quantity = random.randint(1, 5)
        
        # Get product price
        if products_df is not None:
            unit_price = products_df[products_df['product_id'] == product_id]['price'].iloc[0]
        else:
            unit_price = round(random.uniform(10, 500), 2)
        
        order_item = {
            'order_item_id': i,
            'order_id': order_id,
            'product_id': product_id,
            'quantity': quantity,
            'unit_price': unit_price
        }
        order_items.append(order_item)
        
        # Update order total
        item_total = quantity * unit_price
        if order_id in order_totals:
            order_totals[order_id] += item_total
        else:
            order_totals[order_id] = item_total
    
    return pd.DataFrame(order_items), order_totals

def update_order_totals(orders_df, order_totals):
    """Update order total amounts"""
    for order_id, total in order_totals.items():
        orders_df.loc[orders_df['order_id'] == order_id, 'total_amount'] = round(total, 2)
    
    # Fill any remaining orders with random amounts
    orders_df['total_amount'] = orders_df['total_amount'].fillna(
        orders_df['total_amount'].apply(lambda x: round(random.uniform(20, 500), 2) if pd.isna(x) else x)
    )
    
    return orders_df

def main():
    """Generate all CSV files"""
    print("Generating synthetic ecommerce data...")
    
    # Create data directory
    os.makedirs('ecommerce_data', exist_ok=True)
    
    # Generate data
    print("1. Generating suppliers...")
    suppliers_df = generate_suppliers(50)
    suppliers_df.to_csv('ecommerce_data/suppliers.csv', index=False)
    print(f"   Generated {len(suppliers_df)} suppliers")
    
    print("2. Generating customers...")
    customers_df = generate_customers(1000)
    customers_df.to_csv('ecommerce_data/customers.csv', index=False)
    print(f"   Generated {len(customers_df)} customers")
    
    print("3. Generating products...")
    products_df = generate_products(500, 50)
    products_df.to_csv('ecommerce_data/products.csv', index=False)
    print(f"   Generated {len(products_df)} products")
    
    print("4. Generating orders...")
    orders_df = generate_orders(2000, 1000)
    
    print("5. Generating order items...")
    order_items_df, order_totals = generate_order_items(5000, 2000, 500, products_df)
    order_items_df.to_csv('ecommerce_data/order_items.csv', index=False)
    print(f"   Generated {len(order_items_df)} order items")
    
    print("6. Updating order totals...")
    orders_df = update_order_totals(orders_df, order_totals)
    orders_df.to_csv('ecommerce_data/orders.csv', index=False)
    print(f"   Generated {len(orders_df)} orders")
    
    # Print summary
    print("\n=== Data Generation Summary ===")
    print(f"Suppliers: {len(suppliers_df)} records")
    print(f"Customers: {len(customers_df)} records")
    print(f"Products: {len(products_df)} records")
    print(f"Orders: {len(orders_df)} records")
    print(f"Order Items: {len(order_items_df)} records")
    print(f"\nFiles saved in 'ecommerce_data' directory")
    
    # Show sample data
    print("\n=== Sample Data Preview ===")
    print("\nCustomers (first 3 rows):")
    print(customers_df.head(3))
    print("\nProducts (first 3 rows):")
    print(products_df.head(3))
    print("\nOrders (first 3 rows):")
    print(orders_df.head(3))

if __name__ == "__main__":
    main()