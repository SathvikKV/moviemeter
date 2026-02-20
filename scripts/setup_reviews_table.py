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
    
    print("Creating CLEAN.LB_REVIEWS_INDIVIDUAL table...")
    
    # Review ID (generated or composite), TMDB_ID, Reviewer, Rating, Text, Sentiment, TS
    # sentiment_score is -1.0 to 1.0
    sql = """
    CREATE TABLE IF NOT EXISTS CLEAN.LB_REVIEWS_INDIVIDUAL (
        REVIEW_ID VARCHAR(255) PRIMARY KEY,
        TMDB_MOVIE_ID VARCHAR(50),
        REVIEWER_NAME VARCHAR(255),
        RATING_VAL FLOAT,
        REVIEW_TEXT STRING,
        SENTIMENT_SCORE FLOAT,
        FETCH_TS TIMESTAMP_NTZ
    );
    """
    cursor.execute(sql)
    print("Table created (or already exists).")
    
    conn.close()

if __name__ == "__main__":
    main()
