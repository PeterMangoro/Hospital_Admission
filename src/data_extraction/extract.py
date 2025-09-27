import pandas as pd
from config.connect_sqlite import execute_sqlite_query

def extract_admissions():
    """Extracts all admission records from the admissions table in the database."""
    query = "SELECT * FROM admissions"
    print(f"Executing query: {query}")
    try:
        df = execute_sqlite_query(query)
        print(f"Successfully extracted {len(df)} records from admissions table.")
        return df
    except Exception as e:
        print(f"Error extracting admissions data: {e}")
        # Depending on the desired behavior, you might want to raise the exception,
        # return an empty DataFrame, or handle it in another way.
        return pd.DataFrame() # Return empty DataFrame on error