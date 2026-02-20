
import snowflake.connector
import os
from dotenv import load_dotenv

load_dotenv('backend/.env')

try:
    conn = snowflake.connector.connect(
        user=os.getenv('SNOWFLAKE_USER'),
        password=os.getenv('SNOWFLAKE_PASSWORD'),
        account=os.getenv('SNOWFLAKE_ACCOUNT'),
        warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
        database='MOVIEMETER',
        schema='SERVE'
    )
    cur = conn.cursor()
    cur.execute("SELECT title, poster_url FROM MOVIE_SUMMARY LIMIT 3")
    rows = cur.fetchall()
    print("--- DB RESULTS ---")
    for r in rows:
        print(f"Title: {r[0]} | Poster: {r[1]}")
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals(): conn.close()
