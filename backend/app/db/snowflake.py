import snowflake.connector
import os
from contextlib import contextmanager

@contextmanager
def get_db_connection():
    conn = snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database="MOVIEMETER",
        schema="SERVE"
    )
    try:
        yield conn
    finally:
        conn.close()

def execute_query(query: str, params: tuple = None):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            if params:
                cur.execute(query, params)
            else:
                cur.execute(query)
            return cur.fetchall()

def execute_query_dict(query: str, params: tuple = None):
    with get_db_connection() as conn:
        with conn.cursor(snowflake.connector.DictCursor) as cur:
            if params:
                cur.execute(query, params)
            else:
                cur.execute(query)
            return cur.fetchall()
