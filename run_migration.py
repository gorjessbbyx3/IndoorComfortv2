
#!/usr/bin/env python3
"""
Migration runner script
"""
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from migrations.migrate_and_seed import DatabaseMigrator

if __name__ == "__main__":
    print("🚀 Starting Indoor Comfort Systems database migration...")
    
    try:
        migrator = DatabaseMigrator()
        migrator.run_migration()
        print("\n✅ Migration completed successfully!")
        print("📊 Database is ready with sample data")
        print("🔄 Data synced to Upstash Vector database")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        sys.exit(1)
