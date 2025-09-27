#!/usr/bin/env python3
"""
Migration script to initialize SQLite database for Hospital Readmission project.
This script creates the SQLite database with schema and sample data.
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.connect_sqlite import initialize_database, DB_PATH

def main():
    """Main migration function."""
    print("🏥 Hospital Readmission - SQLite Migration")
    print("=" * 50)
    
    print(f"Target database: {DB_PATH}")
    
    # Initialize the database
    success = initialize_database()
    
    if success:
        print("✅ Migration completed successfully!")
        print(f"📁 Database created at: {DB_PATH}")
        print("\n🚀 Ready for Streamlit deployment!")
        
        # Test the database
        print("\n🧪 Testing database connection...")
        try:
            from config.connect_sqlite import execute_sqlite_query
            
            # Test query
            result = execute_sqlite_query("SELECT COUNT(*) as total_patients FROM patients")
            print(f"✅ Database test successful: {result['total_patients'].iloc[0]} patients found")
            
            # Test enriched query
            enriched = execute_sqlite_query("""
                SELECT COUNT(*) as total_admissions 
                FROM admissions a
                JOIN patients p ON a.patient_id = p.patient_id
            """)
            print(f"✅ Join test successful: {enriched['total_admissions'].iloc[0]} admissions found")
            
        except Exception as e:
            print(f"❌ Database test failed: {e}")
            return False
            
    else:
        print("❌ Migration failed!")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
