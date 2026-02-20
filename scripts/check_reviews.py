import snowflake.connector
import os
import sys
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
    
    try:
        print("Checking CLEAN.LB_REVIEWS...")
        # Get count
        cursor.execute("SELECT COUNT(*) FROM CLEAN.LB_REVIEWS")
        count = cursor.fetchone()[0]
        print(f"Total LB Reviews: {count}")
        
        # Get sample
        cursor.execute("""
            SELECT TMDB_MOVIE_ID, REVIEW_TEXT, REVIEW_DATE, RATING 
            FROM CLEAN.LB_REVIEWS 
            WHERE REVIEW_TEXT IS NOT NULL AND LEN(REVIEW_TEXT) > 10 
            LIMIT 3
        """)
        rows = cursor.fetchall()
        
        print("\n--- Sample Reviews ---")
        for r in rows:
            print(f"Movie: {r[0]}, Rating: {r[3]}, Date: {r[2]}")
            print(f"Text: {r[1][:100]}...") # Show first 100 chars
            print("-" * 20)
            
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()
