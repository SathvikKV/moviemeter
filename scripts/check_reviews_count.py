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
    
    print("Checking CLEAN.LB_REVIEWS_INDIVIDUAL count...")
    try:
        cursor.execute("SELECT COUNT(*), AVG(SENTIMENT_SCORE) FROM CLEAN.LB_REVIEWS_INDIVIDUAL")
        row = cursor.fetchone()
        print(f"Total Reviews: {row[0]}")
        print(f"Avg Sentiment: {row[1]}")
        
        cursor.execute("SELECT COUNT(*) FROM CLEAN.LB_REVIEWS_INDIVIDUAL WHERE TMDB_MOVIE_ID = '933260'")
        count_specific = cursor.fetchone()[0]
        print(f"Reviews for 933260: {count_specific}")

        cursor.execute("SELECT TOP 3 REVIEWER_NAME, RATING_VAL, SENTIMENT_SCORE, REVIEW_TEXT, TMDB_MOVIE_ID FROM CLEAN.LB_REVIEWS_INDIVIDUAL WHERE TMDB_MOVIE_ID = '933260'")
        rows = cursor.fetchall()
        for r in rows:
            print(f"- [MID: {r[4]}] {r[0]} ({r[1]}): {r[2]:.2f} -> {r[3][:50]}...")
            
    except Exception as e:
        print(f"Error: {e}")
    
    conn.close()

if __name__ == "__main__":
    main()
