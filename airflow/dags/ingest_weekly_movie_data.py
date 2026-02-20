from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
from datetime import timedelta, datetime
import os
import sys
from dotenv import load_dotenv

# Force load .env from the mounted path in Docker
# Force load .env from the mounted path in Docker
load_dotenv("/opt/airflow/.env", override=True)
import json
import snowflake.connector
import logging

# Add plugins to path so we can import hooks
sys.path.append(os.path.join(os.environ.get("AIRFLOW_HOME", "."), "plugins"))

from hooks.tmdb_hook import TmdbHook
from hooks.rt_hook import RottenTomatoesHook
from hooks.lb_hook import LetterboxdHook

default_args = {
    'owner': 'moviemeter',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=15),
}

def get_snowflake_conn():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE", "MOVIEMETER"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    )

with DAG(
    'ingest_weekly_movie_data',
    default_args=default_args,
    description='Weekly ingestion of movie data from TMDB, RT, and Letterboxd',
    schedule_interval=timedelta(days=7),
    start_date=days_ago(1),
    catchup=False,
) as dag:

    def discover_titles_task(**kwargs):
        # Logic to fetch "now playing" or "popular" from TMDB
        # Mocking discovery of a single ID for demonstration
        movie_ids = [550] # Fight Club
        return movie_ids

    def ingest_tmdb_task(ti):
        movie_ids = ti.xcom_pull(task_ids='discover_titles')
        run_id = ti.run_id
        fetch_ts = datetime.now()
        
        tmdb = TmdbHook()
        conn = get_snowflake_conn()
        cursor = conn.cursor()
        
        try:
            for mid in movie_ids:
                logging.info(f"Fetching TMDB data for {mid}")
                
                # 1. Fetch Details
                details = tmdb.get_movie_details(mid)
                
                # 2. Fetch Credits
                credits = tmdb.get_movie_credits(mid)
                
                # Write to Snowflake
                # TMDB_MOVIE_JSON
                cursor.execute(
                    "INSERT INTO RAW.TMDB_MOVIE_JSON (run_id, tmdb_movie_id, fetch_ts, payload) SELECT %s, %s, %s, PARSE_JSON(%s)",
                    (run_id, mid, fetch_ts, json.dumps(details))
                )
                
                # TMDB_CREDITS_JSON
                cursor.execute(
                    "INSERT INTO RAW.TMDB_CREDITS_JSON (run_id, tmdb_movie_id, fetch_ts, payload) SELECT %s, %s, %s, PARSE_JSON(%s)",
                    (run_id, mid, fetch_ts, json.dumps(credits))
                )
                
            logging.info(f"Ingested TMDB data for {len(movie_ids)} movies")
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    def ingest_rt_task(ti):
        # Mocking slug for Fight Club
        slugs = ["m/fight_club"]
        run_id = ti.run_id
        fetch_ts = datetime.now()
        
        rt = RottenTomatoesHook()
        conn = get_snowflake_conn()
        cursor = conn.cursor()
        
        try:
            for slug in slugs:
                logging.info(f"Fetching RT data for {slug}")
                page = rt.fetch_movie_page(slug)
                
                # Write to RAW.RT_MOVIE_HTML_SNAPSHOTS
                cursor.execute(
                    """INSERT INTO RAW.RT_MOVIE_HTML_SNAPSHOTS 
                       (run_id, rt_movie_slug, fetch_ts, http_status, html, etag, checksum) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (run_id, slug, fetch_ts, page['status_code'], page['html'], None, None)
                )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    def ingest_lb_task(ti):
        # Mocking slug for Fight Club
        slugs = ["fight-club"]
        run_id = ti.run_id
        fetch_ts = datetime.now()
        
        lb = LetterboxdHook()
        conn = get_snowflake_conn()
        cursor = conn.cursor()
        
        try:
            for slug in slugs:
                logging.info(f"Fetching LB data for {slug}")
                page = lb.fetch_film_page(slug)
                
                # Write to RAW.LB_MOVIE_HTML_SNAPSHOTS
                cursor.execute(
                    """INSERT INTO RAW.LB_MOVIE_HTML_SNAPSHOTS 
                       (run_id, lb_film_slug, fetch_ts, html, checksum) 
                       VALUES (%s, %s, %s, %s, %s)""",
                    (run_id, slug, fetch_ts, page['html'], None)
                )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    t1 = PythonOperator(
        task_id='discover_titles',
        python_callable=discover_titles_task,
    )

    t2 = PythonOperator(
        task_id='ingest_tmdb',
        python_callable=ingest_tmdb_task,
    )

    t3 = PythonOperator(
        task_id='ingest_rt',
        python_callable=ingest_rt_task,
    )

    t4 = PythonOperator(
        task_id='ingest_lb',
        python_callable=ingest_lb_task,
    )

    t1 >> t2 >> t3 >> t4
