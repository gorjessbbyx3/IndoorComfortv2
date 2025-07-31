#!/usr/bin/env python3
"""
Simple server startup script for HVAC website
"""
import os
import sys
from config.app import app

if __name__ == '__main__':
    # Set environment variables
    os.environ.setdefault('FLASK_ENV', 'development')
    
    print("🌟 Starting Annette Hale's Indoor Comfort Systems Website")
    print("🔧 Professional HVAC Services - Huntsville, AL & Nationwide")
    print("🌐 Server running on http://0.0.0.0:5000")
    print("📋 Available routes: /air-conditioning, /heating, /specials, /financing")
    
    try:
        app.run(
            host='0.0.0.0', 
            port=5000, 
            debug=True,
            use_reloader=False  # Prevent double startup in Replit
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)