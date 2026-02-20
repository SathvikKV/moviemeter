
import os
import snowflake.connector
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv("backend/.env")

def get_snowflake_conn():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA")
    )

def show_sample():
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    print("\n--- Sample Record from RAW.TMDB_MOVIE_JSON ---")
    cursor.execute("SELECT PAYLOAD FROM RAW.TMDB_MOVIE_JSON LIMIT 1")
    row = cursor.fetchone()
    if row:
        print(json.dumps(json.loads(row[0]), indent=2))
    else:
        print("No rows found!")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    show_sample()
