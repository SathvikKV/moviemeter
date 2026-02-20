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
        schema=os.getenv("SNOWFLAKE_SCHEMA", "SERVE")
    )

def main():
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    try:
        print("Checking SERVE.ML_FEATURES...")
        cursor.execute("""
            SELECT 
                COUNT(*) as Total,
                COUNT(CASE WHEN TRUST_GAP > 0 THEN 1 END) as NonZeroTrustGap,
                COUNT(CASE WHEN OSCAR_BAIT_SCORE > 0 THEN 1 END) as NonZeroOscarBait,
                COUNT(CASE WHEN CREATIVE_RISK_SCORE > 0 THEN 1 END) as NonZeroRisk
            FROM SERVE.ML_FEATURES
        """)
        row = cursor.fetchone()
        print(f"Total Rows: {row[0]}")
        print(f"Non-Zero Trust Gap: {row[1]}")
        print(f"Non-Zero Oscar Bait: {row[2]}")
        print(f"Non-Zero Creative Risk: {row[3]}")
        
        cursor.execute("SELECT TMDB_MOVIE_ID, TRUST_GAP, OSCAR_BAIT_SCORE, CREATIVE_RISK_SCORE FROM SERVE.ML_FEATURES LIMIT 5")
        print("\nSample Data:")
        for r in cursor.fetchall():
            print(r)
            
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()
