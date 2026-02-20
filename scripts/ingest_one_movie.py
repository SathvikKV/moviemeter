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

# Load Env
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
env_path = os.path.join(project_root, "backend", ".env")
load_dotenv(env_path)

# Add plugins
plugins_path = os.path.join(project_root, "airflow", "plugins")
sys.path.append(plugins_path)

try:
    from hooks.tmdb_hook import TmdbHook
    from hooks.rt_hook import RottenTomatoesHook
    from hooks.lb_hook import LetterboxdHook
except ImportError as e:
    logger.error(f"Failed to import hooks: {e}")
    sys.exit(1)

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
    tmdb_id = 933260
    title = "The Substance"
    
    logger.info(f"Ingesting Single Movie: {title} ({tmdb_id})")
    
    run_id = f"manual_single_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    fetch_ts = datetime.now()
    
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    try:
        # 1. TMDB
        tmdb = TmdbHook()
        logger.info("Fetching TMDB details...")
        details = tmdb.get_movie_details(tmdb_id)
        credits = tmdb.get_movie_credits(tmdb_id)
        
        cursor.execute(
            "INSERT INTO RAW.TMDB_MOVIE_JSON (run_id, tmdb_movie_id, fetch_ts, payload) SELECT %s, %s, %s, PARSE_JSON(%s)",
            (run_id, tmdb_id, fetch_ts, json.dumps(details))
        )
        cursor.execute(
            "INSERT INTO RAW.TMDB_CREDITS_JSON (run_id, tmdb_movie_id, fetch_ts, payload) SELECT %s, %s, %s, PARSE_JSON(%s)",
            (run_id, tmdb_id, fetch_ts, json.dumps(credits))
        )
        logger.info("TMDB Ingested.")
        
        # 2. RT
        rt = RottenTomatoesHook()
        slug = "m/the_substance"
        logger.info(f"Fetching RT: {slug}")
        # Note: 2024 movie might be m/the_substance_2024 or just m/the_substance. 
        # Usually checking response code helps. RT hook might not handle 404 gracefully?
        # Let's try simple first.
        try:
            page = rt.fetch_movie_page(slug)
            if page['status_code'] == 200:
                cursor.execute(
                    """INSERT INTO RAW.RT_MOVIE_HTML_SNAPSHOTS 
                       (run_id, tmdb_movie_id, rt_movie_slug, fetch_ts, http_status, html, etag, checksum) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (run_id, tmdb_id, slug, fetch_ts, page['status_code'], page['html'], None, None)
                )
                logger.info("RT Ingested.")
            else:
                logger.warning(f"RT returned {page['status_code']}")
        except Exception as e:
            logger.error(f"RT Failed: {e}")
            
        # 3. Letterboxd
        lb = LetterboxdHook()
        lb_slug = "the-substance"
        logger.info(f"Fetching LB: {lb_slug}")
        try:
            page = lb.fetch_film_page(lb_slug)
            if page['html']:
                 cursor.execute(
                    """INSERT INTO RAW.LB_MOVIE_HTML_SNAPSHOTS 
                       (run_id, tmdb_movie_id, lb_film_slug, fetch_ts, html, checksum) 
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (run_id, tmdb_id, lb_slug, fetch_ts, page['html'], None)
                )
                 logger.info("LB Ingested.")
        except Exception as e:
            logger.error(f"LB Failed: {e}")
            
        conn.commit()
        logger.info("Done.")
        
    except Exception as e:
        logger.error(f"Failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
