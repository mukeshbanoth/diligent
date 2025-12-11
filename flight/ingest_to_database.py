import sqlite3
import pandas as pd
import os
import shutil
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('database_ingestion.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EcommerceDataIngestion:
    def __init__(self, db_path='ecommerce.db', data_dir='ecommerce_data'):
        self.db_path = db_path
        self.data_dir = data_dir
        self.conn = None
        self.ingestion_stats = {}
        
    def create_backup(self):
        """Create backup of existing database"""
        if os.path.exists(self.db_path):
            backup_path = f"{self.db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Database backup created: {backup_path}")
            return backup_path
        return None
    
    def connect_database(self):
        """Connect to SQLite database"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints
            logger.info(f"Connected to database: {self.db_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def create_schema(self):
        """Create database schema with tables and constraints"""
        schema_sql = """
        -- Create customers table
        CREATE TABLE IF NOT EXISTS customers (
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
        CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id INTEGER PRIMARY KEY,
            supplier_name TEXT NOT NULL,
            contact_email TEXT,
            phone TEXT,
            address TEXT,
            country TEXT
        );

        -- Create products table
        CREATE TABLE IF NOT EXISTS products (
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
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            order_date DATE,
            total_amount DECIMAL(10,2),
            status TEXT,
            shipping_address TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        -- Create order_items table
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            unit_price DECIMAL(10,2),
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
        """
        
        try:
            self.conn.executescript(schema_sql)
            self.conn.commit()
            logger.info("Database schema created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create schema: {e}")
            return False
    
    def create_indexes(self):
        """Create indexes for better query performance"""
        indexes_sql = """
        -- Indexes on foreign keys
        CREATE INDEX IF NOT EXISTS idx_products_supplier_id ON products(supplier_id);
        CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id);
        CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);
        CREATE INDEX IF NOT EXISTS idx_order_items_product_id ON order_items(product_id);
        
        -- Indexes on commonly queried columns
        CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email);
        CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date);
        CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
        CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
        """
        
        try:
            self.conn.executescript(indexes_sql)
            self.conn.commit()
            logger.info("Database indexes created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create indexes: {e}")
            return False
    
    def validate_csv_file(self, file_path, required_columns):
        """Validate CSV file exists and has required columns"""
        if not os.path.exists(file_path):
            logger.error(f"CSV file not found: {file_path}")
            return False, None
        
        try:
            df = pd.read_csv(file_path)
            missing_columns = set(required_columns) - set(df.columns)
            if missing_columns:
                logger.error(f"Missing columns in {file_path}: {missing_columns}")
                return False, None
            
            logger.info(f"Validated {file_path}: {len(df)} rows, {len(df.columns)} columns")
            return True, df
        except Exception as e:
            logger.error(f"Error reading {file_path}: {e}")
            return False, None
    
    def clean_data(self, df, table_name):
        """Clean and validate data before insertion"""
        original_count = len(df)
        
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Handle missing values based on table
        if table_name == 'customers':
            df = df.dropna(subset=['first_name', 'last_name', 'email'])
        elif table_name == 'products':
            df = df.dropna(subset=['product_name', 'price'])
            df = df[df['price'] > 0]  # Remove products with zero or negative price
        elif table_name == 'orders':
            df = df.dropna(subset=['customer_id', 'order_date'])
        elif table_name == 'order_items':
            df = df.dropna(subset=['order_id', 'product_id', 'quantity'])
            df = df[df['quantity'] > 0]  # Remove items with zero quantity
        
        cleaned_count = len(df)
        if original_count != cleaned_count:
            logger.warning(f"Cleaned {table_name}: {original_count - cleaned_count} rows removed")
        
        return df
    
    def ingest_table(self, table_name, csv_file, required_columns):
        """Ingest data from CSV to database table"""
        csv_path = os.path.join(self.data_dir, csv_file)
        
        # Validate CSV file
        is_valid, df = self.validate_csv_file(csv_path, required_columns)
        if not is_valid:
            return False
        
        # Clean data
        df = self.clean_data(df, table_name)
        
        try:
            # Use transaction for data integrity
            self.conn.execute("BEGIN TRANSACTION")
            
            # Insert data
            df.to_sql(table_name, self.conn, if_exists='append', index=False)
            
            # Commit transaction
            self.conn.commit()
            
            # Record statistics
            self.ingestion_stats[table_name] = {
                'rows_inserted': len(df),
                'csv_file': csv_file,
                'status': 'success'
            }
            
            logger.info(f"Successfully ingested {len(df)} rows into {table_name}")
            return True
            
        except Exception as e:
            # Rollback on error
            self.conn.rollback()
            logger.error(f"Failed to ingest {table_name}: {e}")
            
            self.ingestion_stats[table_name] = {
                'rows_inserted': 0,
                'csv_file': csv_file,
                'status': 'failed',
                'error': str(e)
            }
            return False
    
    def verify_data_integrity(self):
        """Verify referential integrity and data quality"""
        integrity_checks = []
        
        try:
            # Check foreign key constraints
            cursor = self.conn.cursor()
            
            # Check products.supplier_id references suppliers.supplier_id
            cursor.execute("""
                SELECT COUNT(*) FROM products p 
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id 
                WHERE p.supplier_id IS NOT NULL AND s.supplier_id IS NULL
            """)
            orphaned_products = cursor.fetchone()[0]
            integrity_checks.append(f"Orphaned products (invalid supplier_id): {orphaned_products}")
            
            # Check orders.customer_id references customers.customer_id
            cursor.execute("""
                SELECT COUNT(*) FROM orders o 
                LEFT JOIN customers c ON o.customer_id = c.customer_id 
                WHERE o.customer_id IS NOT NULL AND c.customer_id IS NULL
            """)
            orphaned_orders = cursor.fetchone()[0]
            integrity_checks.append(f"Orphaned orders (invalid customer_id): {orphaned_orders}")
            
            # Check order_items foreign keys
            cursor.execute("""
                SELECT COUNT(*) FROM order_items oi 
                LEFT JOIN orders o ON oi.order_id = o.order_id 
                WHERE oi.order_id IS NOT NULL AND o.order_id IS NULL
            """)
            orphaned_order_items_orders = cursor.fetchone()[0]
            integrity_checks.append(f"Orphaned order_items (invalid order_id): {orphaned_order_items_orders}")
            
            cursor.execute("""
                SELECT COUNT(*) FROM order_items oi 
                LEFT JOIN products p ON oi.product_id = p.product_id 
                WHERE oi.product_id IS NOT NULL AND p.product_id IS NULL
            """)
            orphaned_order_items_products = cursor.fetchone()[0]
            integrity_checks.append(f"Orphaned order_items (invalid product_id): {orphaned_order_items_products}")
            
            # Log integrity check results
            logger.info("Data integrity check results:")
            for check in integrity_checks:
                logger.info(f"  {check}")
                
            return integrity_checks
            
        except Exception as e:
            logger.error(f"Error during integrity check: {e}")
            return []
    
    def generate_summary_report(self):
        """Generate summary report of ingestion process"""
        logger.info("\n" + "="*50)
        logger.info("DATABASE INGESTION SUMMARY REPORT")
        logger.info("="*50)
        
        total_rows = 0
        successful_tables = 0
        
        for table_name, stats in self.ingestion_stats.items():
            status = stats['status']
            rows = stats['rows_inserted']
            total_rows += rows
            
            if status == 'success':
                successful_tables += 1
                logger.info(f"✓ {table_name}: {rows} rows inserted successfully")
            else:
                logger.error(f"✗ {table_name}: Failed - {stats.get('error', 'Unknown error')}")
        
        logger.info(f"\nTotal tables processed: {len(self.ingestion_stats)}")
        logger.info(f"Successful ingestions: {successful_tables}")
        logger.info(f"Total rows inserted: {total_rows}")
        
        # Database statistics
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            
            logger.info(f"\nDatabase contains {len(tables)} tables:")
            for table in tables:
                table_name = table[0]
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                logger.info(f"  {table_name}: {count} records")
                
        except Exception as e:
            logger.error(f"Error getting database statistics: {e}")
    
    def run_ingestion(self):
        """Run complete data ingestion process"""
        logger.info("Starting ecommerce data ingestion process...")
        
        # Create backup
        self.create_backup()
        
        # Connect to database
        if not self.connect_database():
            return False
        
        # Create schema
        if not self.create_schema():
            return False
        
        # Define table ingestion order (respecting foreign key dependencies)
        ingestion_plan = [
            ('suppliers', 'suppliers.csv', ['supplier_id', 'supplier_name']),
            ('customers', 'customers.csv', ['customer_id', 'first_name', 'last_name', 'email']),
            ('products', 'products.csv', ['product_id', 'product_name', 'price', 'supplier_id']),
            ('orders', 'orders.csv', ['order_id', 'customer_id', 'order_date']),
            ('order_items', 'order_items.csv', ['order_item_id', 'order_id', 'product_id', 'quantity'])
        ]
        
        # Ingest each table
        all_successful = True
        for table_name, csv_file, required_columns in ingestion_plan:
            logger.info(f"Ingesting {table_name}...")
            success = self.ingest_table(table_name, csv_file, required_columns)
            if not success:
                all_successful = False
        
        # Create indexes
        if all_successful:
            self.create_indexes()
        
        # Verify data integrity
        self.verify_data_integrity()
        
        # Generate summary report
        self.generate_summary_report()
        
        # Close connection
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
        
        return all_successful

def main():
    """Main function to run the ingestion process"""
    ingestion = EcommerceDataIngestion()
    
    # Check if data directory exists
    if not os.path.exists(ingestion.data_dir):
        logger.error(f"Data directory not found: {ingestion.data_dir}")
        logger.info("Please run generate_ecommerce_data.py first to create the CSV files")
        return
    
    # Run ingestion
    success = ingestion.run_ingestion()
    
    if success:
        logger.info("Data ingestion completed successfully!")
    else:
        logger.error("Data ingestion completed with errors. Check the log for details.")

if __name__ == "__main__":
    main()