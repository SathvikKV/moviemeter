import snowflake.connector
import os
import sys
import logging
from dotenv import load_dotenv
from textblob import TextBlob

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load Env
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
env_path = os.path.join(project_root, "backend", ".env")
load_dotenv(env_path)

# Add scripts dir
sys.path.append(script_dir)
from parsers import parse_lb_reviews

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
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    logger.info("Processing RAW LB -> CLEAN.LB_REVIEWS_INDIVIDUAL (Targeted: The Substance)...")
    
    # Targeted fetch for ID 933260
    cursor.execute("""
    SELECT tmdb_movie_id, html, fetch_ts 
    FROM RAW.LB_MOVIE_HTML_SNAPSHOTS
    WHERE tmdb_movie_id = 933260
    QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY fetch_ts DESC) = 1
    """)
    
    rows = cursor.fetchall()
    data_to_insert = []
    
    for row in rows:
        mid, html, ts = row
        if not html: continue
        
        reviews = parse_lb_reviews(html)
        logger.info(f"Found {len(reviews)} reviews for ID {mid}")
        
        for r in reviews:
            try:
                text = r.get('text', '')
                if not text: continue
                
                # Sentiment Analysis
                blob = TextBlob(text)
                sentiment = blob.sentiment.polarity
                
                reviewer = r.get('reviewer', 'Unknown')
                rid = f"{mid}_{reviewer.replace(' ', '_')}"[:255] # truncate if needed
                rating = r.get('rating_val')
                
                data_to_insert.append((rid, str(mid), reviewer, rating, text, sentiment, ts))
            except Exception as e:
                logger.warning(f"Error processing review: {e}")

    if data_to_insert:
        logger.info(f"Upserting {len(data_to_insert)} Individual LB Reviews...")
        cursor.executemany("""
        MERGE INTO CLEAN.LB_REVIEWS_INDIVIDUAL AS target
        USING (SELECT %s AS rid, %s AS mid, %s AS reviewer, %s AS rating, %s as text, %s as sentiment, %s as ts) AS source
        ON target.REVIEW_ID = source.rid
        WHEN MATCHED THEN UPDATE SET 
            RATING_VAL=source.rating, 
            REVIEW_TEXT=source.text, 
            SENTIMENT_SCORE=source.sentiment, 
            FETCH_TS=source.ts
        WHEN NOT MATCHED THEN INSERT (REVIEW_ID, TMDB_MOVIE_ID, REVIEWER_NAME, RATING_VAL, REVIEW_TEXT, SENTIMENT_SCORE, FETCH_TS) 
        VALUES (source.rid, source.mid, source.reviewer, source.rating, source.text, source.sentiment, source.ts)
        """, data_to_insert)
        
    conn.commit()
    conn.close()
    logger.info("Done.")

if __name__ == "__main__":
    main()
