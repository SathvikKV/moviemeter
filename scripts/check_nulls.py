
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
    cur.execute("SELECT count(*) FROM MOVIE_SUMMARY WHERE poster_url IS NULL OR poster_url = ''")
    row = cur.fetchone()
    print(f"NULL/Empty Posters: {row[0]}")
    
    cur.execute("SELECT count(*) FROM MOVIE_SUMMARY")
    total = cur.fetchone()
    print(f"Total Movies: {total[0]}")

except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals(): conn.close()
