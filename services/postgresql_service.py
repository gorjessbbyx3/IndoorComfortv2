
"""
PostgreSQL Database Service
Production-ready database service using Replit PostgreSQL
"""
import os
import logging
import psycopg2
from psycopg2.extras import RealDictCursor
try:
    from psycopg2 import pool
except ImportError:
    pool = None
from datetime import datetime

logger = logging.getLogger(__name__)

class PostgreSQLService:
    def __init__(self):
        # Get database URL from environment
        self.database_url = os.environ.get('DATABASE_URL')
        
        if not self.database_url:
            logger.error("DATABASE_URL environment variable not found")
            raise ValueError("DATABASE_URL must be set")
        
        # Create connection pool
        try:
            if pool:
                self.connection_pool = pool.SimpleConnectionPool(
                    1, 10, 
                    self.database_url,
                    cursor_factory=RealDictCursor
                )
                logger.info("✓ PostgreSQL connection pool created successfully")
            else:
                logger.error("psycopg2.pool module not available")
                raise ImportError("psycopg2.pool not available")
        except Exception as e:
            logger.error(f"Failed to create connection pool: {e}")
            raise
        
        self.init_database()

    def get_connection(self):
        """Get a connection from the pool"""
        if self.connection_pool:
            return self.connection_pool.getconn()
        return None

    def return_connection(self, conn):
        """Return a connection to the pool"""
        if self.connection_pool and conn:
            self.connection_pool.putconn(conn)

    def init_database(self):
        """Initialize PostgreSQL database with required tables"""
        conn = None
        cur = None
        try:
            conn = self.get_connection()
            if not conn:
                logger.error("Failed to get database connection")
                return
            cur = conn.cursor()

            # Create contacts table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255),
                    phone VARCHAR(20),
                    address TEXT,
                    message TEXT,
                    service VARCHAR(100),
                    budget_range VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status VARCHAR(20) DEFAULT 'new'
                )
            """)

            # Create services table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS services (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    description TEXT,
                    price_min DECIMAL(10,2),
                    price_max DECIMAL(10,2),
                    category VARCHAR(50),
                    active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create bookings table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    id SERIAL PRIMARY KEY,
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

            # Create quotes table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS quotes (
                    id SERIAL PRIMARY KEY,
                    client_name VARCHAR(255) NOT NULL,
                    client_email VARCHAR(255),
                    client_phone VARCHAR(20),
                    quote_title VARCHAR(255),
                    service_type VARCHAR(100),
                    items JSONB,
                    subtotal DECIMAL(10,2),
                    hawaii_tax_rate DECIMAL(5,4) DEFAULT 0.04712,
                    hawaii_tax_amount DECIMAL(10,2),
                    total_amount DECIMAL(10,2),
                    status VARCHAR(50) DEFAULT 'pending',
                    created_date DATE DEFAULT CURRENT_DATE,
                    valid_until DATE,
                    notes TEXT,
                    accepted_date DATE,
                    payment_terms VARCHAR(100) DEFAULT 'Net 30'
                )
            """)

            # Create invoices table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS invoices (
                    id SERIAL PRIMARY KEY,
                    contact_id INTEGER REFERENCES contacts(id),
                    quote_id INTEGER REFERENCES quotes(id),
                    total_amount DECIMAL(10,2),
                    status VARCHAR(20) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    due_date DATE
                )
            """)

            # Create jobs table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id SERIAL PRIMARY KEY,
                    contact_id INTEGER REFERENCES contacts(id),
                    quote_id INTEGER REFERENCES quotes(id),
                    status VARCHAR(20) DEFAULT 'scheduled',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    scheduled_date DATE,
                    service_type VARCHAR(100)
                )
            """)

            # Create contact_messages table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS contact_messages (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255),
                    phone VARCHAR(20),
                    message TEXT,
                    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    source VARCHAR(50) DEFAULT 'contact_form',
                    status VARCHAR(50) DEFAULT 'new',
                    response_sent BOOLEAN DEFAULT FALSE,
                    follow_up_date DATE
                )
            """)

            # Create indexes for contact_messages
            cur.execute("CREATE INDEX IF NOT EXISTS idx_contact_messages_status ON contact_messages(status)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_contact_messages_date ON contact_messages(submission_date)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_contact_messages_source ON contact_messages(source)")

            # Create consultations table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS consultations (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) NOT NULL,
                    phone VARCHAR(20),
                    service VARCHAR(100),
                    preferred_date DATE,
                    description TEXT,
                    budget_range VARCHAR(50),
                    status VARCHAR(20) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create indexes for better performance
            cur.execute("CREATE INDEX IF NOT EXISTS idx_contacts_created_at ON contacts(created_at)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_contacts_status ON contacts(status)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_services_active ON services(active)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_quotes_status ON quotes(status)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_quotes_created_date ON quotes(created_date)")

            conn.commit()
            logger.info("✓ PostgreSQL database initialized successfully")

        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error initializing PostgreSQL database: {e}")
            raise
        finally:
            if cur:
                cur.close()
            if conn:
                self.return_connection(conn)

    def execute_query(self, query, params=None):
        """Execute a query and return results"""
        conn = None
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            if params:
                cur.execute(query, params)
            else:
                cur.execute(query)
            
            if cur.description:  # SELECT query
                result = cur.fetchall()
                return result
            else:  # INSERT/UPDATE/DELETE
                conn.commit()
                return cur.rowcount
                
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error executing query: {e}")
            return []
        finally:
            if conn:
                cur.close()
                self.return_connection(conn)

    def insert_contact(self, name, email, phone=None, message=None, service=None):
        """Insert a new contact"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO contacts (name, email, phone, message, service)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (name, email, phone, message, service))
            
            contact_id = cur.fetchone()['id']
            conn.commit()
            
            logger.info(f"Contact added: {name} (ID: {contact_id})")
            return contact_id
            
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error inserting contact: {e}")
            return None
        finally:
            if conn:
                cur.close()
                self.return_connection(conn)

    def get_contacts(self):
        """Get all contacts"""
        return self.execute_query("SELECT * FROM contacts ORDER BY created_at DESC")

    def get_services(self):
        """Get all active services"""
        return self.execute_query("SELECT * FROM services WHERE active = TRUE ORDER BY name")

    def get_bookings(self):
        """Get all bookings"""
        return self.execute_query("SELECT * FROM bookings ORDER BY created_at DESC")

    def close_connections(self):
        """Close all connections in the pool"""
        if hasattr(self, 'connection_pool'):
            self.connection_pool.closeall()

# Global instance
db_service = None

def init_postgresql_service():
    """Initialize the global PostgreSQL service"""
    global db_service
    db_service = PostgreSQLService()
    return db_service

def get_postgresql_service():
    """Get the global PostgreSQL service instance"""
    return db_service
