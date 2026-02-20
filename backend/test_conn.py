import os
import snowflake.connector
from dotenv import load_dotenv

# Load env variables
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, ".env")
print(f"Loading .env from: {env_path}")
print(f"File exists: {os.path.exists(env_path)}")
load_dotenv(dotenv_path=env_path)

ACCOUNT = os.getenv("SNOWFLAKE_ACCOUNT")
USER = os.getenv("SNOWFLAKE_USER")
PASSWORD = os.getenv("SNOWFLAKE_PASSWORD")
WAREHOUSE = os.getenv("SNOWFLAKE_WAREHOUSE")
DATABASE = os.getenv("SNOWFLAKE_DATABASE")
SCHEMA = os.getenv("SNOWFLAKE_SCHEMA")

print("--- Testing Connection ---")
print(f"Account: {ACCOUNT}")
print(f"User:    {USER}")
print(f"Warehouse: {WAREHOUSE}")
print(f"Database:  {DATABASE}")
# Don't print password obviously, but check length
print(f"Password Length: {len(PASSWORD) if PASSWORD else 0}")

try:
    conn = snowflake.connector.connect(
        user=USER,
        password=PASSWORD,
        account=ACCOUNT,
        warehouse=WAREHOUSE,
        database=DATABASE,
        schema=SCHEMA
    )
    cursor = conn.cursor()
    cursor.execute("SELECT CURRENT_VERSION()")
    row = cursor.fetchone()
    print(f"\nSUCCESS! Connected to Snowflake version: {row[0]}")
    conn.close()
except Exception as e:
    print(f"\nFAILURE: {e}")
