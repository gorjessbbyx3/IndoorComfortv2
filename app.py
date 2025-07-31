import os
import logging
from flask import Flask

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "hvac-business-secret-key-2025")

# Configure database - DuckDB
motherduck_token = os.environ.get('MOTHERDUCK_TOKEN')
if motherduck_token:
    print("🌍 Using MotherDuck cloud database")
    db_path = None
else:
    print("📁 Using local DuckDB database")
    db_path = os.path.join(os.path.dirname(__file__), 'business_platform.duckdb')

# Initialize DuckDB service
from services.duckdb_service import init_duckdb_service
duckdb_service = init_duckdb_service(db_path)

# Register template helpers
try:
    from utils.template_helpers import register_template_helpers
    register_template_helpers(app)
    logging.info("Template helpers registered successfully")
except ImportError as e:
    logging.warning(f"Could not register template helpers: {e}")

logging.info("App initialization complete")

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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)