
import os
import snowflake.connector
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
        schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    )

conn = get_snowflake_conn()
cursor = conn.cursor()
try:
    print("--- RAW.RT_MOVIE_HTML_SNAPSHOTS ---")
    cursor.execute("DESC TABLE RAW.RT_MOVIE_HTML_SNAPSHOTS")
    for row in cursor.fetchall():
        print(row[0], row[1])

    print("\n--- RAW.LB_MOVIE_HTML_SNAPSHOTS ---")
    cursor.execute("DESC TABLE RAW.LB_MOVIE_HTML_SNAPSHOTS")
    for row in cursor.fetchall():
        print(row[0], row[1])
finally:
    cursor.close()
    conn.close()
