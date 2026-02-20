
import os
import snowflake.connector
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
        schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    )

def setup_raw_tables():
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    try:
        print("Recreating RAW tables with TMDB_MOVIE_ID...")
        
        # RT
        cursor.execute("DROP TABLE IF EXISTS RAW.RT_MOVIE_HTML_SNAPSHOTS")
        cursor.execute("""
        CREATE TABLE RAW.RT_MOVIE_HTML_SNAPSHOTS (
            RUN_ID VARCHAR,
            TMDB_MOVIE_ID INT,
            RT_MOVIE_SLUG VARCHAR,
            FETCH_TS TIMESTAMP,
            HTTP_STATUS INT,
            HTML VARCHAR,
            ETAG VARCHAR,
            CHECKSUM VARCHAR
        )
        """)
        
        # LB
        cursor.execute("DROP TABLE IF EXISTS RAW.LB_MOVIE_HTML_SNAPSHOTS")
        cursor.execute("""
        CREATE TABLE RAW.LB_MOVIE_HTML_SNAPSHOTS (
            RUN_ID VARCHAR,
            TMDB_MOVIE_ID INT,
            LB_FILM_SLUG VARCHAR,
            FETCH_TS TIMESTAMP,
            HTML VARCHAR,
            CHECKSUM VARCHAR
        )
        """)
        
        # TMDB Tables (Optional, but good to ensure they exist)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS RAW.TMDB_MOVIE_JSON (
            RUN_ID VARCHAR,
            TMDB_MOVIE_ID INT,
            FETCH_TS TIMESTAMP,
            PAYLOAD VARIANT
        )
        """)
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS RAW.TMDB_CREDITS_JSON (
            RUN_ID VARCHAR,
            TMDB_MOVIE_ID INT,
            FETCH_TS TIMESTAMP,
            PAYLOAD VARIANT
        )
        """)
        
        print("RAW Schema Setup Complete.")
        
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    setup_raw_tables()
