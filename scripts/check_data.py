import os
import snowflake.connector
from dotenv import load_dotenv

# Load env variables
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
env_path = os.path.join(project_root, "backend", ".env")
load_dotenv(env_path)

def get_snowflake_conn():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE", "MOVIEMETER"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    )

def main():
    print("Connecting to Snowflake...")
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    tables = [
        "RAW.TMDB_MOVIE_JSON",
        "RAW.TMDB_CREDITS_JSON",
        "RAW.RT_MOVIE_HTML_SNAPSHOTS",
        "RAW.LB_MOVIE_HTML_SNAPSHOTS"
    ]
    
    print("\n--- Row Counts ---")
    for table in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{table}: {count}")
        except Exception as e:
            print(f"Error checking {table}: {e}")
            
    conn.close()

if __name__ == "__main__":
    main()
