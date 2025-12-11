import sqlite3
import pandas as pd
import os
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EcommerceSQLAnalytics:
    def __init__(self, db_path='ecommerce.db'):
        self.db_path = db_path
        self.conn = None
        
    def connect_database(self):
        """Connect to SQLite database"""
        try:
            if not os.path.exists(self.db_path):
                logger.error(f"Database file not found: {self.db_path}")
                return False
                
            self.conn = sqlite3.connect(self.db_path)
            logger.info(f"Connected to database: {self.db_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def execute_query(self, query, query_name, description=""):
        """Execute SQL query and return results as DataFrame"""
        try:
            logger.info(f"Executing query: {query_name}")
            if description:
                logger.info(f"Description: {description}")
            
            df = pd.read_sql_query(query, self.conn)
            logger.info(f"Query returned {len(df)} rows")
            return df
        except Exception as e:
            logger.error(f"Error executing {query_name}: {e}")
            return None
    
    def customer_order_summary(self):
        """Query 1: Customer Order Summary with Product Details"""
        query = """
        -- Customer Order Summary with Product Details
        WITH customer_stats AS (
            SELECT 
                c.customer_id,
                c.first_name || ' ' || c.last_name AS customer_name,
                c.email,
                COUNT(DISTINCT o.order_id) AS total_orders,
                ROUND(SUM(o.total_amount), 2) AS total_spent,
                ROUND(AVG(o.total_amount), 2) AS avg_order_value
            FROM customers c
            LEFT JOIN orders o ON c.customer_id = o.customer_id
            WHERE o.status != 'cancelled'
            GROUP BY c.customer_id, c.first_name, c.last_name, c.email
        ),
        customer_categories AS (
            SELECT 
                c.customer_id,
                p.category,
                COUNT(*) as category_purchases,
                ROW_NUMBER() OVER (PARTITION BY c.customer_id ORDER BY COUNT(*) DESC) as rn
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN products p ON oi.product_id = p.product_id
            WHERE o.status != 'cancelled'
            GROUP BY c.customer_id, p.category
        )
        SELECT 
            cs.customer_name,
            cs.email,
            cs.total_orders,
            cs.total_spent,
            cs.avg_order_value,
            cc.category AS favorite_category
        FROM customer_stats cs
        LEFT JOIN customer_categories cc ON cs.customer_id = cc.customer_id AND cc.rn = 1
        WHERE cs.total_orders > 0
        ORDER BY cs.total_spent DESC
        LIMIT 20;
        """
        
        return self.execute_query(
            query, 
            "Customer Order Summary",
            "Top 20 customers by spending with their favorite product category"
        )
    
    def supplier_performance_analysis(self):
        """Query 2: Supplier Performance Analysis"""
        query = """
        -- Supplier Performance Analysis
        WITH supplier_metrics AS (
            SELECT 
                s.supplier_id,
                s.supplier_name,
                s.contact_email,
                s.country,
                COUNT(DISTINCT p.product_id) AS total_products,
                ROUND(AVG(p.price), 2) AS avg_product_price,
                COUNT(DISTINCT oi.order_id) AS orders_containing_products,
                ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
            FROM suppliers s
            LEFT JOIN products p ON s.supplier_id = p.supplier_id
            LEFT JOIN order_items oi ON p.product_id = oi.product_id
            LEFT JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled' OR o.status IS NULL
            GROUP BY s.supplier_id, s.supplier_name, s.contact_email, s.country
        ),
        top_products AS (
            SELECT 
                p.supplier_id,
                p.product_name,
                SUM(oi.quantity) AS units_sold,
                ROW_NUMBER() OVER (PARTITION BY p.supplier_id ORDER BY SUM(oi.quantity) DESC) as rn
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'
            GROUP BY p.supplier_id, p.product_name
        )
        SELECT 
            sm.supplier_name,
            sm.contact_email,
            sm.country,
            sm.total_products,
            sm.avg_product_price,
            sm.orders_containing_products,
            sm.total_revenue,
            tp.product_name AS top_selling_product,
            tp.units_sold AS top_product_units_sold
        FROM supplier_metrics sm
        LEFT JOIN top_products tp ON sm.supplier_id = tp.supplier_id AND tp.rn = 1
        WHERE sm.total_products > 0
        ORDER BY sm.total_revenue DESC;
        """
        
        return self.execute_query(
            query,
            "Supplier Performance Analysis", 
            "Supplier performance metrics with top-selling product per supplier"
        )
    
    def product_sales_report(self):
        """Query 3: Product Sales Report with Customer Geography"""
        query = """
        -- Product Sales Report with Customer Geography
        WITH product_sales AS (
            SELECT 
                p.product_id,
                p.product_name,
                p.category,
                SUM(oi.quantity) AS total_units_sold,
                ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
                COUNT(DISTINCT o.customer_id) AS unique_customers,
                ROUND(AVG(oi.unit_price), 2) AS avg_selling_price
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'
            GROUP BY p.product_id, p.product_name, p.category
        ),
        product_geography AS (
            SELECT 
                p.product_id,
                c.city,
                COUNT(*) AS city_sales,
                ROW_NUMBER() OVER (PARTITION BY p.product_id ORDER BY COUNT(*) DESC) as city_rank
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            JOIN orders o ON oi.order_id = o.order_id
            JOIN customers c ON o.customer_id = c.customer_id
            WHERE o.status != 'cancelled'
            GROUP BY p.product_id, c.city
        ),
        top_cities AS (
            SELECT 
                product_id,
                GROUP_CONCAT(city || ' (' || city_sales || ')', ', ') AS top_3_cities
            FROM product_geography
            WHERE city_rank <= 3
            GROUP BY product_id
        ),
        monthly_trends AS (
            SELECT 
                p.product_id,
                strftime('%Y-%m', o.order_date) AS month,
                SUM(oi.quantity) AS monthly_units,
                ROW_NUMBER() OVER (PARTITION BY p.product_id ORDER BY SUM(oi.quantity) DESC) as month_rank
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'
            GROUP BY p.product_id, strftime('%Y-%m', o.order_date)
        )
        SELECT 
            ps.product_name,
            ps.category,
            ps.total_units_sold,
            ps.total_revenue,
            ps.unique_customers,
            ps.avg_selling_price,
            tc.top_3_cities,
            mt.month AS best_selling_month,
            mt.monthly_units AS best_month_units
        FROM product_sales ps
        LEFT JOIN top_cities tc ON ps.product_id = tc.product_id
        LEFT JOIN monthly_trends mt ON ps.product_id = mt.product_id AND mt.month_rank = 1
        ORDER BY ps.total_revenue DESC
        LIMIT 25;
        """
        
        return self.execute_query(
            query,
            "Product Sales Report",
            "Top 25 products by revenue with geographic and seasonal insights"
        )
    
    def monthly_sales_dashboard(self):
        """Query 4: Monthly Sales Dashboard Query"""
        query = """
        -- Monthly Sales Dashboard Query
        WITH monthly_metrics AS (
            SELECT 
                strftime('%Y-%m', o.order_date) AS month,
                COUNT(DISTINCT o.order_id) AS total_orders,
                ROUND(SUM(o.total_amount), 2) AS total_revenue,
                COUNT(DISTINCT o.customer_id) AS active_customers,
                ROUND(AVG(o.total_amount), 2) AS avg_order_value
            FROM orders o
            WHERE o.status != 'cancelled'
            GROUP BY strftime('%Y-%m', o.order_date)
        ),
        new_customers AS (
            SELECT 
                strftime('%Y-%m', c.date_registered) AS month,
                COUNT(*) AS new_customers
            FROM customers c
            GROUP BY strftime('%Y-%m', c.date_registered)
        ),
        monthly_top_products AS (
            SELECT 
                strftime('%Y-%m', o.order_date) AS month,
                p.product_name,
                ROUND(SUM(oi.quantity * oi.unit_price), 2) AS product_revenue,
                ROW_NUMBER() OVER (PARTITION BY strftime('%Y-%m', o.order_date) ORDER BY SUM(oi.quantity * oi.unit_price) DESC) as product_rank
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN products p ON oi.product_id = p.product_id
            WHERE o.status != 'cancelled'
            GROUP BY strftime('%Y-%m', o.order_date), p.product_name
        ),
        monthly_top_customers AS (
            SELECT 
                strftime('%Y-%m', o.order_date) AS month,
                c.first_name || ' ' || c.last_name AS customer_name,
                ROUND(SUM(o.total_amount), 2) AS customer_spending,
                ROW_NUMBER() OVER (PARTITION BY strftime('%Y-%m', o.order_date) ORDER BY SUM(o.total_amount) DESC) as customer_rank
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            WHERE o.status != 'cancelled'
            GROUP BY strftime('%Y-%m', o.order_date), c.customer_id, c.first_name, c.last_name
        ),
        status_distribution AS (
            SELECT 
                strftime('%Y-%m', o.order_date) AS month,
                o.status,
                COUNT(*) AS status_count
            FROM orders o
            GROUP BY strftime('%Y-%m', o.order_date), o.status
        )
        SELECT 
            mm.month,
            mm.total_orders,
            mm.total_revenue,
            mm.active_customers,
            COALESCE(nc.new_customers, 0) AS new_customers,
            mm.avg_order_value,
            mtp.product_name AS top_product,
            mtp.product_revenue AS top_product_revenue,
            mtc.customer_name AS top_customer,
            mtc.customer_spending AS top_customer_spending
        FROM monthly_metrics mm
        LEFT JOIN new_customers nc ON mm.month = nc.month
        LEFT JOIN monthly_top_products mtp ON mm.month = mtp.month AND mtp.product_rank = 1
        LEFT JOIN monthly_top_customers mtc ON mm.month = mtc.month AND mtc.customer_rank = 1
        ORDER BY mm.month DESC;
        """
        
        return self.execute_query(
            query,
            "Monthly Sales Dashboard",
            "Comprehensive monthly business metrics with top performers"
        )
    
    def advanced_analytics(self):
        """Query 5: Advanced Analytics Query"""
        query = """
        -- Advanced Analytics: Customer Lifetime Value and Product Cross-sell
        WITH customer_lifetime_value AS (
            SELECT 
                c.customer_id,
                c.first_name || ' ' || c.last_name AS customer_name,
                c.email,
                MIN(o.order_date) AS first_order_date,
                MAX(o.order_date) AS last_order_date,
                COUNT(DISTINCT o.order_id) AS total_orders,
                ROUND(SUM(o.total_amount), 2) AS lifetime_value,
                ROUND(AVG(o.total_amount), 2) AS avg_order_value,
                ROUND(
                    CASE 
                        WHEN COUNT(DISTINCT o.order_id) > 1 THEN
                            SUM(o.total_amount) / 
                            (CAST((julianday(MAX(o.order_date)) - julianday(MIN(o.order_date))) AS REAL) / 30.0 + 1)
                        ELSE SUM(o.total_amount)
                    END, 2
                ) AS monthly_value
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            WHERE o.status != 'cancelled'
            GROUP BY c.customer_id, c.first_name, c.last_name, c.email
        ),
        customer_segments AS (
            SELECT 
                *,
                CASE 
                    WHEN lifetime_value >= 1000 AND total_orders >= 5 THEN 'VIP'
                    WHEN lifetime_value >= 500 AND total_orders >= 3 THEN 'High Value'
                    WHEN lifetime_value >= 200 AND total_orders >= 2 THEN 'Regular'
                    ELSE 'New/Low Value'
                END AS customer_segment
            FROM customer_lifetime_value
        ),
        product_cross_sell AS (
            SELECT 
                p1.product_name AS product_1,
                p2.product_name AS product_2,
                COUNT(*) AS times_bought_together,
                ROUND(AVG(oi1.unit_price + oi2.unit_price), 2) AS avg_combined_price
            FROM order_items oi1
            JOIN order_items oi2 ON oi1.order_id = oi2.order_id AND oi1.product_id < oi2.product_id
            JOIN products p1 ON oi1.product_id = p1.product_id
            JOIN products p2 ON oi2.product_id = p2.product_id
            JOIN orders o ON oi1.order_id = o.order_id
            WHERE o.status != 'cancelled'
            GROUP BY p1.product_id, p2.product_id, p1.product_name, p2.product_name
            HAVING COUNT(*) >= 3
            ORDER BY times_bought_together DESC
        ),
        supplier_dependency AS (
            SELECT 
                s.supplier_name,
                COUNT(DISTINCT p.product_id) AS products_supplied,
                ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
                ROUND(
                    SUM(oi.quantity * oi.unit_price) * 100.0 / 
                    (SELECT SUM(oi2.quantity * oi2.unit_price) 
                     FROM order_items oi2 
                     JOIN orders o2 ON oi2.order_id = o2.order_id 
                     WHERE o2.status != 'cancelled'), 2
                ) AS revenue_percentage
            FROM suppliers s
            JOIN products p ON s.supplier_id = p.supplier_id
            JOIN order_items oi ON p.product_id = oi.product_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'
            GROUP BY s.supplier_id, s.supplier_name
            ORDER BY revenue_percentage DESC
        )
        SELECT 
            'Customer Segments' AS analysis_type,
            customer_segment AS category,
            COUNT(*) AS count,
            ROUND(AVG(lifetime_value), 2) AS avg_lifetime_value,
            ROUND(AVG(monthly_value), 2) AS avg_monthly_value,
            NULL AS additional_info
        FROM customer_segments
        GROUP BY customer_segment
        
        UNION ALL
        
        SELECT 
            'Top Cross-sell Opportunities' AS analysis_type,
            product_1 || ' + ' || product_2 AS category,
            times_bought_together AS count,
            avg_combined_price AS avg_lifetime_value,
            NULL AS avg_monthly_value,
            'Bought together ' || times_bought_together || ' times' AS additional_info
        FROM product_cross_sell
        LIMIT 5
        
        UNION ALL
        
        SELECT 
            'Supplier Dependency' AS analysis_type,
            supplier_name AS category,
            products_supplied AS count,
            total_revenue AS avg_lifetime_value,
            revenue_percentage AS avg_monthly_value,
            revenue_percentage || '% of total revenue' AS additional_info
        FROM supplier_dependency
        LIMIT 5
        
        ORDER BY analysis_type, count DESC;
        """
        
        return self.execute_query(
            query,
            "Advanced Analytics",
            "Customer segmentation, cross-sell opportunities, and supplier dependency analysis"
        )
    
    def export_results_to_csv(self, df, filename):
        """Export query results to CSV file"""
        if df is not None and not df.empty:
            output_dir = 'query_results'
            os.makedirs(output_dir, exist_ok=True)
            
            filepath = os.path.join(output_dir, filename)
            df.to_csv(filepath, index=False)
            logger.info(f"Results exported to: {filepath}")
            return filepath
        else:
            logger.warning(f"No data to export for {filename}")
            return None
    
    def run_all_queries(self):
        """Execute all SQL queries and export results"""
        if not self.connect_database():
            return False
        
        logger.info("Starting comprehensive SQL analytics...")
        logger.info("="*60)
        
        # Query 1: Customer Order Summary
        df1 = self.customer_order_summary()
        if df1 is not None:
            self.export_results_to_csv(df1, 'customer_order_summary.csv')
            print("\n" + "="*50)
            print("CUSTOMER ORDER SUMMARY (Top 10)")
            print("="*50)
            print(df1.head(10).to_string(index=False))
        
        # Query 2: Supplier Performance
        df2 = self.supplier_performance_analysis()
        if df2 is not None:
            self.export_results_to_csv(df2, 'supplier_performance.csv')
            print("\n" + "="*50)
            print("SUPPLIER PERFORMANCE ANALYSIS (Top 10)")
            print("="*50)
            print(df2.head(10).to_string(index=False))
        
        # Query 3: Product Sales Report
        df3 = self.product_sales_report()
        if df3 is not None:
            self.export_results_to_csv(df3, 'product_sales_report.csv')
            print("\n" + "="*50)
            print("PRODUCT SALES REPORT (Top 10)")
            print("="*50)
            print(df3.head(10).to_string(index=False))
        
        # Query 4: Monthly Sales Dashboard
        df4 = self.monthly_sales_dashboard()
        if df4 is not None:
            self.export_results_to_csv(df4, 'monthly_sales_dashboard.csv')
            print("\n" + "="*50)
            print("MONTHLY SALES DASHBOARD (Last 6 months)")
            print("="*50)
            print(df4.head(6).to_string(index=False))
        
        # Query 5: Advanced Analytics
        df5 = self.advanced_analytics()
        if df5 is not None:
            self.export_results_to_csv(df5, 'advanced_analytics.csv')
            print("\n" + "="*50)
            print("ADVANCED ANALYTICS")
            print("="*50)
            print(df5.to_string(index=False))
        
        # Close connection
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
        
        print("\n" + "="*60)
        print("All query results have been exported to 'query_results' directory")
        print("="*60)
        
        return True

def main():
    """Main function to run SQL analytics"""
    analytics = EcommerceSQLAnalytics()
    
    # Check if database exists
    if not os.path.exists(analytics.db_path):
        logger.error(f"Database file not found: {analytics.db_path}")
        logger.info("Please run ingest_to_database.py first to create the database")
        return
    
    # Run all queries
    success = analytics.run_all_queries()
    
    if success:
        logger.info("SQL analytics completed successfully!")
    else:
        logger.error("SQL analytics completed with errors.")

if __name__ == "__main__":
    main()