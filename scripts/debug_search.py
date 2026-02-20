import snowflake.connector
import os
from dotenv import load_dotenv

# Load env variables
load_dotenv("backend/.env")

def get_snowflake_conn():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE", "MOVIEMETER"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "CLEAN")
    )

def main():
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    print("Checking for 'The Substance' in CLEAN.MOVIES...")
    try:
        # Check by Title
        cursor.execute("SELECT TMDB_MOVIE_ID, TITLE FROM CLEAN.MOVIES WHERE TITLE ILIKE '%Substance%'")
        rows = cursor.fetchall()
        if rows:
            print(f"Found {len(rows)} movies matching 'Substance':")
            for r in rows:
                print(f"- ID: {r[0]}, Title: {r[1]}")
        else:
            print("No movies found matching 'Substance'.")
            
        # Check by ID 1160360
        print("\nChecking by ID 1160360...")
        cursor.execute("SELECT TMDB_MOVIE_ID, TITLE FROM CLEAN.MOVIES WHERE TMDB_MOVIE_ID = 1160360")
        row = cursor.fetchone()
        if row:
            print(f"Found by ID: {row}")
        else:
            print("Not found by ID 1160360.")
            
    except Exception as e:
        print(f"Error: {e}")
    
    conn.close()

if __name__ == "__main__":
    main()
