
import os
import sys
import snowflake.connector
from dotenv import load_dotenv
import logging
from datetime import datetime
import json
from textblob import TextBlob

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load env variables
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
env_path = os.path.join(project_root, "backend", ".env")
load_dotenv(env_path)

# Add scripts dir to path to import parsers
sys.path.append(script_dir)
try:
    from parsers import parse_rt_html, parse_lb_html, parse_lb_reviews
except ImportError:
    # Fallback if running from root
    from scripts.parsers import parse_rt_html, parse_lb_html, parse_lb_reviews

def get_snowflake_conn():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE", "MOVIEMETER"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    )

def setup_clean_schema(cursor):
    logger.info("Ensuring CLEAN schema and tables exist...")
    cursor.execute("CREATE SCHEMA IF NOT EXISTS CLEAN")
    
    # 1. Movies Metadata
    cursor.execute("""
    CREATE OR REPLACE TABLE CLEAN.MOVIES (
        TMDB_MOVIE_ID INT,
        TITLE STRING,
        RELEASE_DATE DATE,
        POSTER_URL STRING,
        COLLECTION_ID INT,
        BUDGET FLOAT,
        REVENUE FLOAT,
        ORIGINAL_LANGUAGE STRING,
        RUNTIME INT,
        VOTE_COUNT INT,
        VOTE_AVERAGE FLOAT,
        OVERVIEW STRING,
        GENRES ARRAY,
        FETCH_TS TIMESTAMP,
        PRIMARY KEY (TMDB_MOVIE_ID)
    )
    """)

    # 2. RT Reviews
    cursor.execute("""
    CREATE OR REPLACE TABLE CLEAN.RT_REVIEWS (
        TMDB_MOVIE_ID INT,
        TOMATOMETER INT,
        AUDIENCE_SCORE INT,
        CONSENSUS STRING,
        FETCH_TS TIMESTAMP,
        PRIMARY KEY (TMDB_MOVIE_ID)
    )
    """)
    
    # 3. LB Reviews
    cursor.execute("""
    CREATE OR REPLACE TABLE CLEAN.LB_REVIEWS (
        TMDB_MOVIE_ID INT,
        AVG_RATING FLOAT,
        RATING_COUNT INT,
        FETCH_TS TIMESTAMP,
        PRIMARY KEY (TMDB_MOVIE_ID)
    )
    """)
    
    # 4. Movie Credits (Cast/Crew)
    cursor.execute("""
    CREATE OR REPLACE TABLE CLEAN.CREDITS (
        TMDB_MOVIE_ID INT,
        CAST ARRAY,
        DIRECTORS ARRAY,
        WRITERS ARRAY,
        FETCH_TS TIMESTAMP,
        PRIMARY KEY (TMDB_MOVIE_ID)
    )
    """)
    
    # 5. Production Companies
    cursor.execute("""
    CREATE OR REPLACE TABLE CLEAN.PRODUCTION_COMPANIES (
        TMDB_MOVIE_ID INT,
        COMPANIES ARRAY,
        FETCH_TS TIMESTAMP,
        PRIMARY KEY (TMDB_MOVIE_ID)
    )
    """)
    
    # 6. LB Reviews Individual
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS CLEAN.LB_REVIEWS_INDIVIDUAL (
        REVIEW_ID VARCHAR(255) PRIMARY KEY,
        TMDB_MOVIE_ID VARCHAR(50),
        REVIEWER_NAME VARCHAR(255),
        RATING_VAL FLOAT,
        REVIEW_TEXT STRING,
        SENTIMENT_SCORE FLOAT,
        FETCH_TS TIMESTAMP_NTZ
    );
    """)
    
    
    
def process_raw_credits(conn, cursor):
    logger.info("Processing RAW TMDB CREDITS -> CLEAN.CREDITS...")
    
    # Extract cast and crew (Directors, Writers) from JSON payload
    # Director: job='Director' in crew
    # Writers: job='Screenplay' or 'Writer' in crew
    
    query = """
    MERGE INTO CLEAN.CREDITS AS target
    USING (
        SELECT 
            c.tmdb_movie_id,
            -- Extract top 10 cast members
            TRANSFORM(
                FILTER(c.payload:cast, x -> x:order < 10), 
                x -> x:name::STRING
            ) as cast_list,
            -- Extract Directors
            TRANSFORM(
                FILTER(c.payload:crew, x -> x:job = 'Director'),
                x -> x:name::STRING
            ) as directors_list,
            -- Extract Writers
            TRANSFORM(
                FILTER(c.payload:crew, x -> x:job IN ('Screenplay', 'Writer')),
                x -> x:name::STRING
            ) as writers_list,
            c.fetch_ts
        FROM RAW.TMDB_CREDITS_JSON c
        QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY c.fetch_ts DESC) = 1
    ) AS source
    ON target.tmdb_movie_id = source.tmdb_movie_id
    WHEN MATCHED THEN
        UPDATE SET 
            cast = source.cast_list,
            directors = source.directors_list,
            writers = source.writers_list,
            fetch_ts = source.fetch_ts
    WHEN NOT MATCHED THEN
        INSERT (tmdb_movie_id, cast, directors, writers, fetch_ts)
        VALUES (source.tmdb_movie_id, source.cast_list, source.directors_list, source.writers_list, source.fetch_ts)
    """
    try:
        cursor.execute(query)
        logger.info("CLEAN.CREDITS updated.")
    except Exception as e:
        logger.warning(f"Failed to update CLEAN.CREDITS: {e}")

def process_raw_production_companies(conn, cursor):
    logger.info("Processing RAW TMDB JSON -> CLEAN.PRODUCTION_COMPANIES...")
    
    # Production companies are in the main movie details json
    query = """
    MERGE INTO CLEAN.PRODUCTION_COMPANIES AS target
    USING (
        SELECT 
            m.tmdb_movie_id,
            TRANSFORM(m.payload:production_companies, x -> x:name::STRING) as company_list,
            m.fetch_ts
        FROM RAW.TMDB_MOVIE_JSON m
        QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY m.fetch_ts DESC) = 1
    ) AS source
    ON target.tmdb_movie_id = source.tmdb_movie_id
    WHEN MATCHED THEN
        UPDATE SET 
            companies = source.company_list,
            fetch_ts = source.fetch_ts
    WHEN NOT MATCHED THEN
        INSERT (tmdb_movie_id, companies, fetch_ts)
        VALUES (source.tmdb_movie_id, source.company_list, source.fetch_ts)
    """
    try:
        cursor.execute(query)
        logger.info("CLEAN.PRODUCTION_COMPANIES updated.")
    except Exception as e:
        logger.warning(f"Failed to update CLEAN.PRODUCTION_COMPANIES: {e}")

def process_raw_tmdb(conn, cursor):
    logger.info("Processing RAW TMDB JSON -> CLEAN.MOVIES...")
    
    # Use Snowflake JSON manipulation directly for speed
    query = """
    MERGE INTO CLEAN.MOVIES AS target
    USING (
        SELECT 
            m.payload:id::INT as tmdb_movie_id,
            m.payload:title::STRING as title,
            m.payload:release_date::DATE as release_date,
            'https://image.tmdb.org/t/p/w500' || m.payload:poster_path::STRING as poster_url,
            m.payload:belongs_to_collection:id::INT as collection_id,
            m.payload:budget::FLOAT as budget,
            m.payload:revenue::FLOAT as revenue,
            m.payload:original_language::STRING as orig_lang,
            m.payload:runtime::INT as runtime,
            m.payload:vote_count::INT as vote_count,
            m.payload:vote_average::FLOAT as vote_average,
            m.payload:overview::STRING as overview,
            m.payload:genres as genres,
            m.fetch_ts as fetch_ts
        FROM RAW.TMDB_MOVIE_JSON m
        QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY m.fetch_ts DESC) = 1
    ) AS source
    ON target.tmdb_movie_id = source.tmdb_movie_id
    WHEN MATCHED THEN
        UPDATE SET 
            title = source.title,
            release_date = source.release_date,
            poster_url = source.poster_url,
            collection_id = source.collection_id,
            budget = source.budget,
            revenue = source.revenue,
            original_language = source.orig_lang,
            runtime = source.runtime,
            vote_count = source.vote_count,
            vote_average = source.vote_average,
            overview = source.overview,
            genres = source.genres,
            fetch_ts = source.fetch_ts
    WHEN NOT MATCHED THEN
        INSERT (tmdb_movie_id, title, release_date, poster_url, collection_id, budget, revenue, original_language, runtime, vote_count, vote_average, overview, genres, fetch_ts)
        VALUES (source.tmdb_movie_id, source.title, source.release_date, source.poster_url, source.collection_id, source.budget, source.revenue, source.orig_lang, source.runtime, source.vote_count, source.vote_average, source.overview, source.genres, source.fetch_ts)
    """
    cursor.execute(query)
    logger.info("CLEAN.MOVIES updated.")

def process_raw_rt(conn, cursor):
    logger.info("Processing RAW RT HTML -> CLEAN.RT_REVIEWS...")
    # Get latest snapshot per movie
    cursor.execute("""
    SELECT tmdb_movie_id, html, fetch_ts 
    FROM RAW.RT_MOVIE_HTML_SNAPSHOTS
    QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY fetch_ts DESC) = 1
    """)
    
    rows = cursor.fetchall()
    data_to_insert = []
    
    for row in rows:
        mid, html, ts = row
        if not html: continue
        
        parsed = parse_rt_html(html)
        # Only insert if we found at least one score
        if parsed['tomatometer'] is not None or parsed['audience_score'] is not None:
             # handle None values for insertion
             tom = parsed['tomatometer'] 
             aud = parsed['audience_score']
             con = parsed.get('critics_consensus')
             data_to_insert.append((mid, tom, aud, con, ts))
    
    if data_to_insert:
        logger.info(f"Upserting {len(data_to_insert)} RT records...")
        cursor.executemany("""
        MERGE INTO CLEAN.RT_REVIEWS AS target
        USING (SELECT %s AS id, %s AS tom, %s AS aud, %s AS con, %s as ts) AS source
        ON target.TMDB_MOVIE_ID = source.id
        WHEN MATCHED THEN UPDATE SET TOMATOMETER=source.tom, AUDIENCE_SCORE=source.aud, CONSENSUS=source.con, FETCH_TS=source.ts
        WHEN NOT MATCHED THEN INSERT (TMDB_MOVIE_ID, TOMATOMETER, AUDIENCE_SCORE, CONSENSUS, FETCH_TS) VALUES (source.id, source.tom, source.aud, source.con, source.ts)
        """, data_to_insert)

def process_raw_lb(conn, cursor):
    logger.info("Processing RAW LB HTML -> CLEAN.LB_REVIEWS...")
    cursor.execute("""
    SELECT tmdb_movie_id, html, fetch_ts 
    FROM RAW.LB_MOVIE_HTML_SNAPSHOTS
    QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY fetch_ts DESC) = 1
    """)
    
    rows = cursor.fetchall()
    data_to_insert = []
    
    for row in rows:
        mid, html, ts = row
        if not html: continue
        
        parsed = parse_lb_html(html)
        if parsed['avg_rating'] is not None:
             data_to_insert.append((mid, parsed['avg_rating'], parsed['rating_count'], ts))
             
    if data_to_insert:
        logger.info(f"Upserting {len(data_to_insert)} LB records...")
        cursor.executemany("""
        MERGE INTO CLEAN.LB_REVIEWS AS target
        USING (SELECT %s AS id, %s AS avg, %s AS cnt, %s as ts) AS source
        ON target.TMDB_MOVIE_ID = source.id
        WHEN MATCHED THEN UPDATE SET AVG_RATING=source.avg, RATING_COUNT=source.cnt, FETCH_TS=source.ts
        WHEN NOT MATCHED THEN INSERT (TMDB_MOVIE_ID, AVG_RATING, RATING_COUNT, FETCH_TS) VALUES (source.id, source.avg, source.cnt, source.ts)
        """, data_to_insert)

def process_raw_lb_individual_reviews(conn, cursor):
    logger.info("Processing RAW LB -> CLEAN.LB_REVIEWS_INDIVIDUAL...")
    cursor.execute("""
    SELECT tmdb_movie_id, html, fetch_ts 
    FROM RAW.LB_MOVIE_HTML_SNAPSHOTS
    QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY fetch_ts DESC) = 1
    """)
    
    rows = cursor.fetchall()
    data_to_insert = []
    
    for row in rows:
        mid, html, ts = row
        if not html: continue
        
        reviews = parse_lb_reviews(html)
        for r in reviews:
            try:
                text = r.get('text', '')
                if not text: continue
                
                # Sentiment Analysis
                blob = TextBlob(text)
                sentiment = blob.sentiment.polarity
                
                reviewer = r.get('reviewer', 'Unknown')
                # Create a simple composite ID: MID_REVIEWER (might have collisions if same reviewer reviews multiple times, unlikely for LB snapshot)
                # Better: MID_REVIEWER_HASH or just strict MID_REVIEWER if unique per snapshot
                # We'll use MID_REVIEWER for now and replace spaces
                rid = f"{mid}_{reviewer.replace(' ', '_')}"
                
                rating = r.get('rating_val')
                
                data_to_insert.append((rid, str(mid), reviewer, rating, text, sentiment, ts))
            except Exception as e:
                logger.warning(f"Error processing review for movie {mid}: {e}")
                continue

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

def update_serve_layer(cursor):
    logger.info("Updating SERVE.MOVIE_SUMMARY from CLEAN layer...")
    
    # Now we join purely on CLEAN tables
    query = """
    MERGE INTO SERVE.MOVIE_SUMMARY AS target
    USING (
        SELECT 
            m.tmdb_movie_id,
            m.title,
            m.release_date,
            m.poster_url,
            COALESCE(rt.TOMATOMETER, 0) as rt_tomatometer,
            COALESCE(rt.AUDIENCE_SCORE, 0) as rt_audience_score,
            COALESCE(lb.AVG_RATING, 0) as lb_avg_rating,
            CASE 
                WHEN m.budget > 0 THEN (m.revenue / m.budget) 
                ELSE 0 
            END as roi_proxy
        FROM CLEAN.MOVIES m
        LEFT JOIN CLEAN.RT_REVIEWS rt ON m.TMDB_MOVIE_ID = rt.TMDB_MOVIE_ID
        LEFT JOIN CLEAN.LB_REVIEWS lb ON m.TMDB_MOVIE_ID = lb.TMDB_MOVIE_ID
    ) AS source
    ON target.tmdb_movie_id = source.tmdb_movie_id
    WHEN MATCHED THEN
        UPDATE SET 
            title = source.title,
            release_date = source.release_date,
            poster_url = source.poster_url,
            rt_tomatometer = source.rt_tomatometer,
            rt_audience_score = source.rt_audience_score,
            lb_avg_rating = source.lb_avg_rating,
            roi_proxy = source.roi_proxy
    WHEN NOT MATCHED THEN
        INSERT (tmdb_movie_id, title, release_date, poster_url, rt_tomatometer, rt_audience_score, lb_avg_rating, roi_proxy)
        VALUES (source.tmdb_movie_id, source.title, source.release_date, source.poster_url, source.rt_tomatometer, source.rt_audience_score, source.lb_avg_rating, source.roi_proxy);
    """
    cursor.execute(query)
    logger.info("SERVE layer updated.")

def main():
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    try:
        setup_clean_schema(cursor)
        
        # ETL Steps
        # Step 1: Process TMDB data
        process_raw_tmdb(conn, cursor)
        
        # Step 2: Process Credits & Production Companies
        process_raw_credits(conn, cursor)
        process_raw_production_companies(conn, cursor)
        
        # Step 3: Process RT & LB
        process_raw_rt(conn, cursor)
        process_raw_lb(conn, cursor)
        process_raw_lb_individual_reviews(conn, cursor)
        
        # Step 4: Update SERVE layer
        update_serve_layer(cursor)
        
        conn.commit()
        logger.info("Pipeline Run Complete!")
    except Exception as e:
        logger.error(f"Pipeline Failed: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()
