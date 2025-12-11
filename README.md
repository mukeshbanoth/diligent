#  E-Commerce Data Pipeline Project (Cursor IDE AI-SDLC Exercise)

This project demonstrates a complete mini data engineering workflow built using **Cursor IDE**, including:

- Generating synthetic e-commerce data
- Storing data in CSV format
- Ingesting the data into a SQLite database
- Running SQL JOIN queries to analyze the dataset
- Managing the workflow with Git & GitHub

This assignment follows the instructions from the Cursor (AI-SDLC) tool exercise and showcases automation, data processing, and SQL skills.

##  Project Structure

project/
├── generate_ecommerce_data.py
├── ingest_to_database.py
├── execute_sql_queries.py
├── customers.csv
├── products.csv
├── orders.csv
├── order_items.csv
├── payments.csv
├── ecommerce.db
├── ecommerce_data_generation_prompt.md
├── database_ingestion_prompt.md
├── sql_query_generation_prompt.md
└── README.md

##  Workflow Overview

### 1️ Generate Synthetic E-Commerce Data

```bash
python generate_ecommerce_data.py
```

### 2️ Ingest CSV Files into SQLite Database

```bash
python ingest_to_database.py
```

### 3️ Run SQL Queries

```bash
python execute_sql_queries.py
```

##  Example SQL Query

```sql
SELECT 
    c.name AS customer_name,
    p.product_name,
    oi.quantity,
    (oi.quantity * p.price) AS total_amount,
    o.order_date,
    pay.status
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON oi.product_id = p.product_id
JOIN payments pay ON o.order_id = pay.order_id;
```

##  Technologies Used

- Python 3
- Pandas
- Faker
- SQLite3
- Cursor IDE
- Git & GitHub

##  Output Deliverables

- 5 CSV files
- SQLite database
- SQL query outputs

##  Author

Banoth Mukesh
