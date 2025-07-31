"""
DuckDB Database Service
Replaces PostgreSQL with DuckDB for local file-based database
"""
import duckdb
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DuckDBService:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get DuckDB connection"""
        return duckdb.connect(self.db_path)
    
    def init_database(self):
        """Initialize DuckDB database with basic tables (no seeding)"""
        try:
            with self.get_connection() as conn:
                # Create basic tables without any data
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS contacts (
                        id INTEGER PRIMARY KEY,
                        name VARCHAR(100),
                        email VARCHAR(100),
                        phone VARCHAR(20),
                        message TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        status VARCHAR(20) DEFAULT 'new'
                    )
                """)
                
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS services (
                        id INTEGER PRIMARY KEY,
                        name VARCHAR(100),
                        description TEXT,
                        price_min DECIMAL(10,2),
                        price_max DECIMAL(10,2),
                        category VARCHAR(50),
                        active BOOLEAN DEFAULT TRUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS bookings (
                        id INTEGER PRIMARY KEY,
                        customer_name VARCHAR(100),
                        customer_email VARCHAR(100),
                        customer_phone VARCHAR(20),
                        service_name VARCHAR(100),
                        booking_date DATE,
                        booking_time TIME,
                        status VARCHAR(20) DEFAULT 'pending',
                        notes TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                logger.info("DuckDB database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing DuckDB database: {e}")
    
    def execute_query(self, query, params=None):
        """Execute a query and return results"""
        try:
            with self.get_connection() as conn:
                if params:
                    result = conn.execute(query, params).fetchall()
                else:
                    result = conn.execute(query).fetchall()
                return result
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return []
    
    def insert_contact(self, name, email, phone=None, message=None):
        """Insert a new contact (no seeding, real data only)"""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    INSERT INTO contacts (name, email, phone, message)
                    VALUES (?, ?, ?, ?)
                """, [name, email, phone, message])
                logger.info(f"Contact added: {name}")
                return True
        except Exception as e:
            logger.error(f"Error inserting contact: {e}")
            return False
    
    def get_contacts(self):
        """Get all contacts"""
        return self.execute_query("SELECT * FROM contacts ORDER BY created_at DESC")
    
    def get_services(self):
        """Get all active services"""
        return self.execute_query("SELECT * FROM services WHERE active = TRUE ORDER BY name")
    
    def get_bookings(self):
        """Get all bookings"""
        return self.execute_query("SELECT * FROM bookings ORDER BY created_at DESC")

# Global instance
db_service = None

def init_duckdb_service(db_path):
    """Initialize the global DuckDB service"""
    global db_service
    db_service = DuckDBService(db_path)
    return db_service

def get_duckdb_service():
    """Get the global DuckDB service instance"""
    return db_service