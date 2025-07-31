import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class Base(DeclarativeBase):
    pass

# Initialize Flask app with absolute template and static folder paths
import os
template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static'))
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = os.environ.get("SESSION_SECRET", "business-platform-secret-key-2025")

# Configure database - MotherDuck cloud DuckDB
# Check for MotherDuck token, fallback to local DuckDB
motherduck_token = os.environ.get('MOTHERDUCK_TOKEN')
if motherduck_token:
    print("🌍 Using MotherDuck cloud database")
    db_path = None  # MotherDuck doesn't need local file
else:
    print("⚠️  No MOTHERDUCK_TOKEN found, using local DuckDB")
    db_path = os.path.join(os.path.dirname(__file__), '..', 'business_platform.duckdb')

# Initialize DuckDB service (MotherDuck or local)
from services.duckdb_service import init_duckdb_service
duckdb_service = init_duckdb_service(db_path)

# Remove SQLAlchemy completely for simplicity
# No database seeding - empty database ready for real data

# Print startup message only for admin routes
import os
if os.environ.get('FLASK_ENV') == 'development' or '/admin' in os.environ.get('REQUEST_URI', ''):
    print("\n🏢 Business Management Platform")
    print("🌟 Professional service management and CRM system") 
    print("📊 Analytics, scheduling, and customer engagement")
    print("🔧 Template ready for customization")
    print("\nBuilt for service-based businesses\n")

# Register template helpers
try:
    from utils.template_helpers import register_template_helpers
    register_template_helpers(app)
    logging.info("Template helpers registered successfully")
except ImportError as e:
    logging.warning(f"Could not register template helpers: {e}")

# DuckDB tables are created automatically by the service
# No seeding or sample data - clean database ready for real business data

# Import and register all routes
try:
    import routes
    import routes_public
    from routes_admin import register_admin_routes
    register_admin_routes(app)

    from routes_api import register_api_routes
    register_api_routes(app)

    from routes_hvac import register_hvac_routes
    register_hvac_routes(app)

    from routes_file_storage import register_file_storage_routes
    register_file_storage_routes(app)

    logging.info("All routes registered successfully")
except ImportError as e:
    logging.error(f"Route import error: {e}")

logging.info("App initialization complete")