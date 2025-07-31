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
    def __init__(self, db_path=None):
        # Try MotherDuck first, but fallback to local on any error
        self.motherduck_token = os.environ.get('MOTHERDUCK_TOKEN')
        self.use_motherduck = False

        if self.motherduck_token and len(self.motherduck_token.split('.')) == 3:
            try:
                # Test MotherDuck connection
                test_conn = duckdb.connect(f"md:?motherduck_token={self.motherduck_token}")
                test_conn.execute("SELECT 1")
                test_conn.close()

                self.connection_string = f"md:?motherduck_token={self.motherduck_token}"
                self.use_motherduck = True
                logger.info("✓ Using MotherDuck cloud database")
            except Exception as e:
                logger.warning(f"MotherDuck connection failed: {e}")
                self.use_motherduck = False

        if not self.use_motherduck:
            # Fallback to local DuckDB
            self.db_path = db_path or 'business_platform.duckdb'
            self.connection_string = self.db_path
            logger.info("📁 Using local DuckDB database")

        self.init_database()

    def get_connection(self):
        """Get DuckDB connection (MotherDuck or local)"""
        return duckdb.connect(self.connection_string)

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
                        service VARCHAR(100),
                        budget_range VARCHAR(50),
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

                # File storage tables
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS file_storage (
                        id INTEGER PRIMARY KEY,
                        file_id VARCHAR(50) UNIQUE,
                        original_name VARCHAR(255),
                        stored_name VARCHAR(255),
                        storage_path VARCHAR(500),
                        category VARCHAR(50),
                        file_hash VARCHAR(64),
                        file_size BIGINT,
                        mime_type VARCHAR(100),
                        job_id VARCHAR(50),
                        uploaded_by VARCHAR(50),
                        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        metadata TEXT,
                        is_active BOOLEAN DEFAULT TRUE
                    )
                """)

                # Photo management tables
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS photo_documentation (
                        id INTEGER PRIMARY KEY,
                        photo_id VARCHAR(50) UNIQUE,
                        job_id VARCHAR(50),
                        file_storage_id INTEGER,
                        photo_type VARCHAR(20), -- 'before', 'after', 'progress', 'materials'
                        is_cover BOOLEAN DEFAULT FALSE,
                        sequence_order INTEGER DEFAULT 0,
                        tags TEXT,
                        notes TEXT,
                        gps_latitude DECIMAL(10, 8),
                        gps_longitude DECIMAL(11, 8),
                        device_info TEXT,
                        uploaded_by VARCHAR(50),
                        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        modified_date TIMESTAMP,
                        modified_by VARCHAR(50),
                        FOREIGN KEY (file_storage_id) REFERENCES file_storage(id)
                    )
                """)

                # Document storage tables
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS document_storage (
                        id INTEGER PRIMARY KEY,
                        document_id VARCHAR(50) UNIQUE,
                        file_storage_id INTEGER,
                        document_type VARCHAR(50), -- 'invoice', 'quote', 'contract', 'permit', 'receipt'
                        job_id VARCHAR(50),
                        client_id VARCHAR(50),
                        title VARCHAR(255),
                        description TEXT,
                        tags TEXT,
                        version INTEGER DEFAULT 1,
                        parent_document_id VARCHAR(50),
                        is_current_version BOOLEAN DEFAULT TRUE,
                        expiry_date DATE,
                        access_level VARCHAR(20) DEFAULT 'internal', -- 'public', 'client', 'internal', 'restricted'
                        uploaded_by VARCHAR(50),
                        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (file_storage_id) REFERENCES file_storage(id)
                    )
                """)

                # Backup management table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS backup_history (
                        id INTEGER PRIMARY KEY,
                        backup_id VARCHAR(50) UNIQUE,
                        backup_type VARCHAR(20), -- 'daily', 'weekly', 'monthly', 'manual'
                        backup_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        backup_path VARCHAR(500),
                        file_count INTEGER,
                        backup_size BIGINT,
                        status VARCHAR(20) DEFAULT 'completed', -- 'in_progress', 'completed', 'failed'
                        notes TEXT,
                        created_by VARCHAR(50)
                    )
                """)

                # File access log for security tracking
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS file_access_log (
                        id INTEGER PRIMARY KEY,
                        file_id VARCHAR(50),
                        action VARCHAR(20), -- 'upload', 'download', 'view', 'delete', 'modify'
                        user_id VARCHAR(50),
                        ip_address VARCHAR(45),
                        user_agent TEXT,
                        access_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        success BOOLEAN DEFAULT TRUE,
                        notes TEXT
                    )
                """)

                # Create indexes for better performance
                conn.execute("CREATE INDEX IF NOT EXISTS idx_file_storage_job_id ON file_storage(job_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_file_storage_category ON file_storage(category)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_photo_job_id ON photo_documentation(job_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_photo_type ON photo_documentation(photo_type)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_document_job_id ON document_storage(job_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_document_type ON document_storage(document_type)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_backup_date ON backup_history(backup_date)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_access_log_file_id ON file_access_log(file_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_access_log_date ON file_access_log(access_date)")

                # Create consultations table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS consultations (
                        id INTEGER PRIMARY KEY,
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

                # Quotes table with Hawaii tax support
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS quotes (
                        id INTEGER PRIMARY KEY,
                        client_name VARCHAR(255) NOT NULL,
                        client_email VARCHAR(255),
                        client_phone VARCHAR(20),
                        quote_title VARCHAR(255),
                        service_type VARCHAR(100),
                        items JSON,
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

                # Contact messages table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS contact_messages (
                        id INTEGER PRIMARY KEY,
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

                # Create contacts table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS contacts (
                        id INTEGER PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        email VARCHAR(255),
                        phone VARCHAR(20),
                        address TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        status VARCHAR(20) DEFAULT 'active'
                    )
                """)

                # Create invoices table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS invoices (
                        id INTEGER PRIMARY KEY,
                        contact_id INTEGER,
                        quote_id INTEGER,
                        total_amount DECIMAL(10,2),
                        status VARCHAR(20) DEFAULT 'pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        due_date DATE
                    )
                """)

                # Create jobs table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS jobs (
                        id INTEGER PRIMARY KEY,
                        contact_id INTEGER,
                        quote_id INTEGER,
                        status VARCHAR(20) DEFAULT 'scheduled',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        scheduled_date DATE,
                        service_type VARCHAR(100)
                    )
                """)

                # Create or use database in MotherDuck
                if self.use_motherduck:
                    db_name = os.environ.get('MOTHERDUCK_DATABASE', 'business_platform')
                    conn.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
                    conn.execute(f"USE {db_name}")
                    logger.info(f"MotherDuck database '{db_name}' initialized successfully")
                else:
                    logger.info("Local DuckDB database initialized successfully")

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