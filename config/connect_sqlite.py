import sqlite3
import pandas as pd
import os
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / "data" / "hospital_readmission.db"

def get_sqlite_connection():
    """Create and return a SQLite database connection."""
    # Ensure the data directory exists
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Create connection
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # Enable column access by name
    return conn

def get_sqlite_engine():
    """Create and return a SQLite engine compatible with pandas."""
    # For pandas compatibility, we'll use sqlite3 directly
    # SQLAlchemy is not needed for SQLite in this simple case
    return get_sqlite_connection()

def execute_sqlite_query(query, params=None):
    """Execute a SQL query and return results as DataFrame."""
    conn = get_sqlite_connection()
    try:
        if params:
            df = pd.read_sql_query(query, conn, params=params)
        else:
            df = pd.read_sql_query(query, conn)
        return df
    finally:
        conn.close()

def initialize_database():
    """Initialize the SQLite database with schema and data."""
    # Check if database already exists
    if DB_PATH.exists():
        print(f"Database already exists at {DB_PATH}")
        return True
    
    try:
        # Read and execute the SQL schema file
        schema_file = PROJECT_ROOT / "src" / "database" / "hospital_readmission_sqlite.sql"
        
        if not schema_file.exists():
            print(f"Schema file not found: {schema_file}")
            return False
        
        conn = get_sqlite_connection()
        cursor = conn.cursor()
        
        # Read and execute the SQL file
        with open(schema_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Execute the script (SQLite doesn't support multiple statements in one execute)
        # Split by semicolon and execute each statement
        statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement.upper().startswith(('CREATE', 'INSERT', 'PRAGMA')):
                try:
                    cursor.execute(statement)
                except sqlite3.Error as e:
                    print(f"Error executing statement: {statement[:50]}... Error: {e}")
                    continue
        
        conn.commit()
        conn.close()
        
        print(f"Database initialized successfully at {DB_PATH}")
        return True
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        return False

# For backward compatibility with existing code
engine = get_sqlite_engine()

if __name__ == "__main__":
    # Initialize database when run directly
    initialize_database()
