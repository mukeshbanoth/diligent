# Prompt: Ingest Ecommerce Data into SQLite Database

Create a Python script to ingest the 5 CSV files into a SQLite database with proper schema design and relationships.

## Requirements:

### 1. Database Schema Creation
Create tables with appropriate data types and constraints:

```sql
-- Create customers table
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    date_registered DATE,
    city TEXT,
    state TEXT,
    country TEXT
);

-- Create suppliers table  
CREATE TABLE suppliers (
    supplier_id INTEGER PRIMARY KEY,
    supplier_name TEXT NOT NULL,
    contact_email TEXT,
    phone TEXT,
    address TEXT,
    country TEXT
);

-- Create products table
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT,
    price DECIMAL(10,2),
    stock_quantity INTEGER,
    supplier_id INTEGER,
    date_added DATE,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);

-- Create orders table
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date DATE,
    total_amount DECIMAL(10,2),
    status TEXT,
    shipping_address TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Create order_items table
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price DECIMAL(10,2),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
```

### 2. Python Script Requirements
- Use sqlite3 and pandas libraries
- Read each CSV file and validate data
- Handle data type conversions (dates, decimals)
- Implement error handling for constraint violations
- Create indexes on foreign keys for performance
- Add data validation (check for nulls, duplicates)
- Print progress and summary statistics
- Include transaction handling for data integrity

### 3. Additional Features
- Create database backup before ingestion
- Log any data quality issues found
- Generate summary report of ingested records
- Add indexes for common query patterns