
from config.app import app

# Import all routes after app initialization
try:
    import routes
    import routes_public
    from routes_admin import register_admin_routes
    register_admin_routes(app)
    import routes_api  # Add API routes
    
    # Register enhanced file storage routes
    from routes_file_storage import register_file_storage_routes
    register_file_storage_routes(app)
    
    print("All routes imported successfully")
    print("Enhanced file storage routes registered")
except ImportError as e:
    print(f"Route import error: {e}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
