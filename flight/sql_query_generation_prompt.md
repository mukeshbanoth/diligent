# Prompt: Generate Complex SQL Queries with Multiple Joins

Create SQL queries that demonstrate complex joins across the ecommerce database tables to generate meaningful business insights.

## Required Queries:

### 1. Customer Order Summary with Product Details
Write a query that joins customers, orders, order_items, and products to show:
- Customer name and email
- Total number of orders per customer
- Total amount spent per customer
- Most frequently purchased product category
- Average order value per customer

### 2. Supplier Performance Analysis
Create a query joining suppliers, products, order_items, and orders to display:
- Supplier name and contact info
- Total products supplied
- Total revenue generated from their products
- Number of orders containing their products
- Average product price by supplier
- Top-selling product from each supplier

### 3. Product Sales Report with Customer Geography
Build a query that combines all tables to show:
- Product name and category
- Total units sold
- Revenue per product
- Number of unique customers who bought it
- Top 3 cities where the product is most popular
- Seasonal sales trends (by month)

### 4. Monthly Sales Dashboard Query
Generate a comprehensive monthly report joining multiple tables:
- Month and year
- Total orders and revenue
- Number of new customers
- Top 5 products by revenue
- Top 5 customers by spending
- Average order value
- Order status distribution

### 5. Advanced Analytics Query
Create a complex query for business intelligence:
- Customer lifetime value calculation
- Product cross-sell analysis (products frequently bought together)
- Customer segmentation based on purchase behavior
- Supplier dependency analysis
- Inventory turnover rates

## Query Requirements:
- Use appropriate JOIN types (INNER, LEFT, RIGHT as needed)
- Include aggregate functions (SUM, COUNT, AVG, MAX, MIN)
- Use window functions where applicable
- Add proper GROUP BY and ORDER BY clauses
- Include date filtering and formatting
- Use subqueries or CTEs for complex calculations
- Add comments explaining the business logic
- Optimize for performance with proper indexing suggestions