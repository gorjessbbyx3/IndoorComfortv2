
"""
Database Migration and Seeding Script
Creates PostgreSQL tables and seeds data for Indoor Comfort Systems
"""
import os
import sys
import logging
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, date, timedelta
import json

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.upstash_vector_service import init_upstash_vector_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseMigrator:
    def __init__(self):
        self.db_url = os.environ.get('DATABASE_URL')
        if not self.db_url:
            raise ValueError("DATABASE_URL environment variable not set")
        
        # Initialize Upstash Vector service
        self.vector_service = init_upstash_vector_service()
        
    def get_connection(self):
        return psycopg2.connect(self.db_url, cursor_factory=RealDictCursor)
    
    def create_tables(self):
        """Create all required tables"""
        logger.info("Creating database tables...")
        
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                # Clients table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS clients (
                        client_id SERIAL PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        email VARCHAR(255),
                        phone VARCHAR(20),
                        address TEXT,
                        notes TEXT,
                        status VARCHAR(50) DEFAULT 'active',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Contacts table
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
                        status VARCHAR(20) DEFAULT 'new',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Service categories table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS service_categories (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(100) NOT NULL,
                        description TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Service types table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS service_types (
                        id SERIAL PRIMARY KEY,
                        category_id INTEGER REFERENCES service_categories(id),
                        name VARCHAR(200) NOT NULL,
                        description TEXT,
                        price_min DECIMAL(10,2),
                        price_max DECIMAL(10,2),
                        status VARCHAR(20) DEFAULT 'active',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Quotes table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS quotes (
                        id SERIAL PRIMARY KEY,
                        client_id INTEGER REFERENCES clients(client_id),
                        quote_number VARCHAR(50) UNIQUE,
                        client_name VARCHAR(255) NOT NULL,
                        client_email VARCHAR(255),
                        client_phone VARCHAR(20),
                        service_type VARCHAR(100),
                        items JSONB,
                        subtotal DECIMAL(10,2),
                        hawaii_tax_rate DECIMAL(5,4) DEFAULT 0.04712,
                        hawaii_tax_amount DECIMAL(10,2),
                        total_amount DECIMAL(10,2),
                        status VARCHAR(50) DEFAULT 'pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        valid_until DATE,
                        notes TEXT
                    )
                """)
                
                # Jobs table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS jobs (
                        id SERIAL PRIMARY KEY,
                        client_id INTEGER REFERENCES clients(client_id),
                        quote_id INTEGER REFERENCES quotes(id),
                        job_number VARCHAR(50) UNIQUE,
                        service_type VARCHAR(100),
                        status VARCHAR(20) DEFAULT 'scheduled',
                        scheduled_date DATE,
                        completion_date DATE,
                        notes TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Invoices table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS invoices (
                        id SERIAL PRIMARY KEY,
                        client_id INTEGER REFERENCES clients(client_id),
                        quote_id INTEGER REFERENCES quotes(id),
                        job_id INTEGER REFERENCES jobs(id),
                        invoice_number VARCHAR(50) UNIQUE,
                        amount_due DECIMAL(10,2),
                        status VARCHAR(20) DEFAULT 'pending',
                        due_date DATE,
                        paid_date DATE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create indexes
                cur.execute("CREATE INDEX IF NOT EXISTS idx_clients_email ON clients(email)")
                cur.execute("CREATE INDEX IF NOT EXISTS idx_contacts_created_at ON contacts(created_at)")
                cur.execute("CREATE INDEX IF NOT EXISTS idx_quotes_status ON quotes(status)")
                cur.execute("CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status)")
                cur.execute("CREATE INDEX IF NOT EXISTS idx_invoices_status ON invoices(status)")
                
                conn.commit()
                logger.info("✓ Database tables created successfully")
    
    def seed_service_categories(self):
        """Seed service categories"""
        logger.info("Seeding service categories...")
        
        categories = [
            {'name': 'Air Conditioning', 'description': 'AC installation, repair, and maintenance services'},
            {'name': 'Heating', 'description': 'Heating system installation and repair'},
            {'name': 'Indoor Air Quality', 'description': 'Air purification and quality improvement'},
            {'name': 'Commercial HVAC', 'description': 'Commercial heating and cooling solutions'},
            {'name': 'Emergency Services', 'description': '24/7 emergency HVAC repairs'},
            {'name': 'Maintenance', 'description': 'Regular HVAC system maintenance'}
        ]
        
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                for category in categories:
                    cur.execute("""
                        INSERT INTO service_categories (name, description)
                        VALUES (%(name)s, %(description)s)
                        ON CONFLICT DO NOTHING
                    """, category)
                conn.commit()
                logger.info(f"✓ Seeded {len(categories)} service categories")
    
    def seed_service_types(self):
        """Seed service types"""
        logger.info("Seeding service types...")
        
        services = [
            # Air Conditioning
            {'category': 'Air Conditioning', 'name': 'Central AC Installation', 'description': 'Complete central air conditioning system installation', 'price_min': 3500, 'price_max': 8000},
            {'category': 'Air Conditioning', 'name': 'AC Repair', 'description': 'Professional air conditioning repair services', 'price_min': 150, 'price_max': 800},
            {'category': 'Air Conditioning', 'name': 'Ductless Mini-Split Installation', 'description': 'Energy-efficient ductless AC system installation', 'price_min': 2500, 'price_max': 5000},
            {'category': 'Air Conditioning', 'name': 'AC Maintenance', 'description': 'Regular AC system tune-up and maintenance', 'price_min': 120, 'price_max': 250},
            
            # Heating
            {'category': 'Heating', 'name': 'Heat Pump Installation', 'description': 'Energy-efficient heat pump system installation', 'price_min': 4000, 'price_max': 9000},
            {'category': 'Heating', 'name': 'Furnace Repair', 'description': 'Professional furnace repair and diagnostics', 'price_min': 150, 'price_max': 600},
            {'category': 'Heating', 'name': 'Boiler Service', 'description': 'Boiler maintenance and repair services', 'price_min': 200, 'price_max': 800},
            
            # Indoor Air Quality
            {'category': 'Indoor Air Quality', 'name': 'Air Purifier Installation', 'description': 'Whole-home air purification system', 'price_min': 800, 'price_max': 2500},
            {'category': 'Indoor Air Quality', 'name': 'Duct Cleaning', 'description': 'Professional air duct cleaning service', 'price_min': 300, 'price_max': 700},
            {'category': 'Indoor Air Quality', 'name': 'Humidity Control', 'description': 'Humidifier and dehumidifier installation', 'price_min': 500, 'price_max': 1500},
            
            # Commercial HVAC
            {'category': 'Commercial HVAC', 'name': 'Commercial AC Installation', 'description': 'Large-scale commercial cooling systems', 'price_min': 10000, 'price_max': 50000},
            {'category': 'Commercial HVAC', 'name': 'Rooftop Unit Service', 'description': 'Commercial rooftop HVAC unit maintenance', 'price_min': 300, 'price_max': 1200},
            
            # Emergency Services
            {'category': 'Emergency Services', 'name': '24/7 Emergency Repair', 'description': 'Emergency HVAC repair service', 'price_min': 200, 'price_max': 1000},
            {'category': 'Emergency Services', 'name': 'After-Hours Service', 'description': 'After-hours emergency HVAC service', 'price_min': 250, 'price_max': 1200}
        ]
        
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                # Get category IDs
                cur.execute("SELECT id, name FROM service_categories")
                category_map = {row['name']: row['id'] for row in cur.fetchall()}
                
                for service in services:
                    category_id = category_map.get(service['category'])
                    if category_id:
                        cur.execute("""
                            INSERT INTO service_types (category_id, name, description, price_min, price_max)
                            VALUES (%(category_id)s, %(name)s, %(description)s, %(price_min)s, %(price_max)s)
                            ON CONFLICT DO NOTHING
                        """, {
                            'category_id': category_id,
                            'name': service['name'],
                            'description': service['description'],
                            'price_min': service['price_min'],
                            'price_max': service['price_max']
                        })
                
                conn.commit()
                logger.info(f"✓ Seeded {len(services)} service types")
    
    def seed_sample_clients(self):
        """Seed sample clients"""
        logger.info("Seeding sample clients...")
        
        clients = [
            {
                'name': 'John Smith',
                'email': 'john.smith@email.com',
                'phone': '(808) 555-0101',
                'address': '123 Ala Moana Blvd, Honolulu, HI 96813',
                'notes': 'Residential customer - central AC needs replacement'
            },
            {
                'name': 'Maria Garcia',
                'email': 'maria.garcia@email.com',
                'phone': '(808) 555-0102',
                'address': '456 Kalakaua Ave, Honolulu, HI 96815',
                'notes': 'Commercial client - office building HVAC maintenance'
            },
            {
                'name': 'David Kim',
                'email': 'david.kim@email.com',
                'phone': '(808) 555-0103',
                'address': '789 Kapiolani Blvd, Honolulu, HI 96814',
                'notes': 'Heat pump installation for new home'
            },
            {
                'name': 'Sarah Johnson',
                'email': 'sarah.johnson@email.com',
                'phone': '(808) 555-0104',
                'address': '321 Ward Ave, Honolulu, HI 96814',
                'notes': 'Indoor air quality concerns - needs consultation'
            }
        ]
        
        client_ids = []
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                for client in clients:
                    cur.execute("""
                        INSERT INTO clients (name, email, phone, address, notes)
                        VALUES (%(name)s, %(email)s, %(phone)s, %(address)s, %(notes)s)
                        RETURNING client_id
                    """, client)
                    client_ids.append(cur.fetchone()['client_id'])
                
                conn.commit()
                logger.info(f"✓ Seeded {len(clients)} sample clients")
                return client_ids
    
    def seed_sample_contacts(self):
        """Seed sample contacts"""
        logger.info("Seeding sample contacts...")
        
        contacts = [
            {
                'name': 'Alex Thompson',
                'email': 'alex.thompson@email.com',
                'phone': '(808) 555-0201',
                'message': 'Need urgent AC repair - unit not cooling properly',
                'service': 'AC Repair',
                'budget_range': '$500-$1000'
            },
            {
                'name': 'Lisa Chen',
                'email': 'lisa.chen@email.com',
                'phone': '(808) 555-0202',
                'message': 'Looking for quotes on ductless mini-split installation',
                'service': 'Ductless Mini-Split Installation',
                'budget_range': '$3000-$5000'
            },
            {
                'name': 'Mike Torres',
                'email': 'mike.torres@email.com',
                'phone': '(808) 555-0203',
                'message': 'Commercial building needs HVAC maintenance contract',
                'service': 'Commercial HVAC',
                'budget_range': '$10000+'
            }
        ]
        
        contact_ids = []
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                for contact in contacts:
                    cur.execute("""
                        INSERT INTO contacts (name, email, phone, message, service, budget_range)
                        VALUES (%(name)s, %(email)s, %(phone)s, %(message)s, %(service)s, %(budget_range)s)
                        RETURNING id
                    """, contact)
                    contact_ids.append(cur.fetchone()['id'])
                
                conn.commit()
                logger.info(f"✓ Seeded {len(contacts)} sample contacts")
                return contact_ids
    
    def sync_to_upstash_vector(self):
        """Sync PostgreSQL data to Upstash Vector database"""
        logger.info("Syncing data to Upstash Vector database...")
        
        if not self.vector_service:
            logger.error("Upstash Vector service not initialized")
            return
        
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                # Sync contacts
                cur.execute("SELECT * FROM contacts")
                contacts = cur.fetchall()
                
                for contact in contacts:
                    contact_data = dict(contact)
                    contact_id = f"contact_{contact_data['id']}"
                    
                    # Convert datetime to string
                    if contact_data.get('created_at'):
                        contact_data['created_at'] = contact_data['created_at'].isoformat()
                    
                    self.vector_service.upsert_contact(contact_id, contact_data)
                
                # Sync services
                cur.execute("""
                    SELECT st.*, sc.name as category_name 
                    FROM service_types st 
                    LEFT JOIN service_categories sc ON st.category_id = sc.id 
                    WHERE st.status = 'active'
                """)
                services = cur.fetchall()
                
                for service in services:
                    service_data = dict(service)
                    service_id = f"service_{service_data['id']}"
                    
                    # Convert datetime and decimal
                    if service_data.get('created_at'):
                        service_data['created_at'] = service_data['created_at'].isoformat()
                    if service_data.get('price_min'):
                        service_data['price_min'] = float(service_data['price_min'])
                    if service_data.get('price_max'):
                        service_data['price_max'] = float(service_data['price_max'])
                    
                    service_data['category'] = service_data.get('category_name', '')
                    service_data['active'] = service_data.get('status') == 'active'
                    
                    self.vector_service.upsert_service(service_id, service_data)
                
                logger.info(f"✓ Synced {len(contacts)} contacts and {len(services)} services to Upstash Vector")
    
    def run_migration(self):
        """Run complete migration process"""
        logger.info("Starting database migration and seeding...")
        
        try:
            # Create tables
            self.create_tables()
            
            # Seed data
            self.seed_service_categories()
            self.seed_service_types()
            client_ids = self.seed_sample_clients()
            contact_ids = self.seed_sample_contacts()
            
            # Sync to Upstash Vector
            self.sync_to_upstash_vector()
            
            logger.info("✓ Database migration and seeding completed successfully!")
            logger.info(f"Created {len(client_ids)} clients and {len(contact_ids)} contacts")
            
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            raise

if __name__ == "__main__":
    migrator = DatabaseMigrator()
    migrator.run_migration()
