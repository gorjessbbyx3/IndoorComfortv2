
from config.app import app

# Import all routes after app initialization
try:
    import routes
    import routes_public
    from routes_admin import register_admin_routes
    register_admin_routes(app)
    import routes_api  # Add API routes
    print("All routes imported successfully")
except ImportError as e:
    print(f"Route import error: {e}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
