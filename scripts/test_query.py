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
    
    query = """
    SELECT 
        ms.tmdb_movie_id,
        ms.title,
        ms.release_date,
        ms.poster_url,
        ms.rt_tomatometer,
        ms.rt_audience_score,
        ms.lb_avg_rating,
        ms.roi_proxy,
        ml.TRUST_GAP,
        ml.OSCAR_BAIT_SCORE,
        ml.CREATIVE_RISK_SCORE
    FROM SERVE.MOVIE_SUMMARY ms
    LEFT JOIN SERVE.ML_FEATURES ml ON ms.tmdb_movie_id = ml.tmdb_movie_id
    ORDER BY ms.release_date DESC
    LIMIT 3
    """
    
    cur.execute(query)
    rows = cur.fetchall()
    
    print(f"Query returned {len(rows)} rows")
    for row in rows:
        print(f"\nMovie: {row[1]}")
        print(f"  Poster URL: {row[3]}")
        print(f"  Trust Gap: {row[8]}")
        print(f"  Oscar Bait: {row[9]}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    if 'conn' in locals(): conn.close()
