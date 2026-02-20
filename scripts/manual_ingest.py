import sys
import os
import json
import logging
from datetime import datetime
import snowflake.connector
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 1. Load Env Vars
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
env_path = os.path.join(project_root, "backend", ".env")

logger.info(f"Loading environment from: {env_path}")
load_dotenv(env_path)

# 2. Add plugins to path
plugins_path = os.path.join(project_root, "airflow", "plugins")
sys.path.append(plugins_path)

try:
    from hooks.tmdb_hook import TmdbHook
    from hooks.rt_hook import RottenTomatoesHook
    from hooks.lb_hook import LetterboxdHook
except ImportError as e:
    logger.error(f"Failed to import hooks: {e}")
    logger.error(f"Plugins path added: {plugins_path}")
    sys.exit(1)

# 3. Snowflake Connection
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
    logger.info("Starting Manual Ingestion...")
    
    # Run ID for this manual execution
    run_id = f"manual_script_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    fetch_ts = datetime.now()

    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    try:
        # --- Task 1: Discover ---
        logger.info("--- Discovery ---")

        tmdb = TmdbHook()
        movie_ids = []
        movies_map = {} # storage for titles to generate slugs later
        
        # Fetch 10 pages (approx 200 movies)
        for page in range(1, 11):
            logger.info(f"Fetching Now Playing Page {page}...")
            try:
                now_playing = tmdb.get_now_playing(page=page)
                results = now_playing.get('results', [])
                for m in results:
                    movie_ids.append(m['id'])
                    movies_map[m['id']] = m['title']
                import time
                time.sleep(0.2) # polite delay
            except Exception as e:
                logger.error(f"Failed to fetch page {page}: {e}")
        
        # Deduplicate
        movie_ids = list(set(movie_ids))
        logger.info(f"Discovered {len(movie_ids)} unique movies to ingest.")

        # --- Task 2: TMDB ---
        logger.info("--- Ingesting TMDB ---")
        count = 0
        import time
        for mid in movie_ids:
            count += 1
            try:
                if count % 10 == 0:
                    logger.info(f"Ingesting TMDB movie {count}/{len(movie_ids)} (ID: {mid})")
                
                details = tmdb.get_movie_details(mid)
                credits = tmdb.get_movie_credits(mid)
                
                cursor.execute(
                    "INSERT INTO RAW.TMDB_MOVIE_JSON (run_id, tmdb_movie_id, fetch_ts, payload) SELECT %s, %s, %s, PARSE_JSON(%s)",
                    (run_id, mid, fetch_ts, json.dumps(details))
                )
                cursor.execute(
                    "INSERT INTO RAW.TMDB_CREDITS_JSON (run_id, tmdb_movie_id, fetch_ts, payload) SELECT %s, %s, %s, PARSE_JSON(%s)",
                    (run_id, mid, fetch_ts, json.dumps(credits))
                )
                time.sleep(0.1) # Rate limit protection
            except Exception as e:
                 logger.error(f"Failed to ingest TMDB ID {mid}: {e}")
        logger.info("TMDB Ingestion Complete.")

        # --- Task 3: Rotten Tomatoes ---
        logger.info("--- Ingesting RT ---")
        rt = RottenTomatoesHook()
        
        # Naive slug generation
        slugs = []
        for mid in movie_ids:
             title = movies_map.get(mid, "")
             if title:
                 clean_title = title.lower().replace(" ", "_").replace(":", "").replace("-", "_")
                 slugs.append((mid, f"m/{clean_title}"))
        
        logger.info(f"Generated {len(slugs)} RT slugs.")

        count = 0
        for mid, slug in slugs:
            count += 1
            if count % 10 == 0:
                logger.info(f"Ingesting RT slug {count}/{len(slugs)}: {slug}")
            try:
                page = rt.fetch_movie_page(slug)
                cursor.execute(
                    """INSERT INTO RAW.RT_MOVIE_HTML_SNAPSHOTS 
                       (run_id, tmdb_movie_id, rt_movie_slug, fetch_ts, http_status, html, etag, checksum) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (run_id, mid, slug, fetch_ts, page['status_code'], page['html'], None, None)
                )
                time.sleep(0.5) # Gentle on scraping
            except Exception as e:
                logger.error(f"Failed to fetch RT slug {slug}: {e}")
        logger.info("RT Ingestion Complete.")

        # --- Task 4: Letterboxd ---
        logger.info("--- Ingesting Letterboxd ---")
        lb = LetterboxdHook()
        
        # Naive: "The Batman" -> "the-batman"
        lb_slugs = []
        for mid in movie_ids:
             title = movies_map.get(mid, "")
             if title:
                 clean_title = title.lower().replace(" ", "-").replace(":", "").replace("_", "-")
                 # Remove non-alphanumeric chars for cleaner slugs (simplified)
                 clean_title = "".join(c for c in clean_title if c.isalnum() or c == '-')
                 lb_slugs.append((mid, clean_title))

        logger.info(f"Generated {len(lb_slugs)} LB slugs.")

        count = 0
        for mid, slug in lb_slugs:
            count += 1
            if count % 10 == 0:
                 logger.info(f"Ingesting LB slug {count}/{len(lb_slugs)}: {slug}")
            try:
                page = lb.fetch_film_page(slug)
                cursor.execute(
                    """INSERT INTO RAW.LB_MOVIE_HTML_SNAPSHOTS 
                       (run_id, tmdb_movie_id, lb_film_slug, fetch_ts, html, checksum) 
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (run_id, mid, slug, fetch_ts, page['html'], None)
                )
                time.sleep(0.5) # Gentle on scraping
            except Exception as e:
                logger.error(f"Failed to fetch LB slug {slug}: {e}")
        logger.info("Letterboxd Ingestion Complete.")
        
        logger.info("All tasks finished successfully.")
        conn.commit()

    except Exception as e:
        logger.error(f"Ingestion Failed: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()
