# Prompt: Generate Synthetic Ecommerce Data

Create synthetic ecommerce data across 5 CSV files with realistic relationships between entities. Generate the following files:

## 1. customers.csv
- customer_id (unique identifier)
- first_name, last_name
- email (unique)
- phone
- date_registered
- city, state, country
- Generate 1000 customers

## 2. products.csv
- product_id (unique identifier)
- product_name
- category (Electronics, Clothing, Books, Home & Garden, Sports)
- price (decimal)
- stock_quantity
- supplier_id
- date_added
- Generate 500 products

## 3. orders.csv
- order_id (unique identifier)
- customer_id (foreign key to customers)
- order_date
- total_amount
- status (pending, shipped, delivered, cancelled)
- shipping_address
- Generate 2000 orders

## 4. order_items.csv
- order_item_id (unique identifier)
- order_id (foreign key to orders)
- product_id (foreign key to products)
- quantity
- unit_price
- Generate 5000 order items (multiple items per order)

## 5. suppliers.csv
- supplier_id (unique identifier)
- supplier_name
- contact_email
- phone
- address
- country
- Generate 50 suppliers

## Data Requirements:
- Use realistic names, emails, and addresses
- Ensure referential integrity (all foreign keys must exist)
- Include data from the last 2 years
- Make prices realistic for each category
- Vary order quantities and frequencies per customer
- Include some cancelled/returned orders for realism