import snowflake.connector
import os
import sys
from dotenv import load_dotenv
from bs4 import BeautifulSoup

# Load env variables
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
env_path = os.path.join(project_root, "backend", ".env")
load_dotenv(env_path)

# Add scripts dir to path to import parsers
sys.path.append(script_dir)
from parsers import parse_lb_reviews

def get_snowflake_conn():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE", "MOVIEMETER"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    )

# Add scripts dir to path to import parsers
sys.path.append(os.path.join(project_root, "scripts"))
from parsers import parse_lb_reviews

def main():
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    tmdb_id = 933260
    print(f"Fetching HTML for TMDB ID {tmdb_id} from RAW.LB_MOVIE_HTML_SNAPSHOTS...")
    
    cursor.execute(f"SELECT html FROM RAW.LB_MOVIE_HTML_SNAPSHOTS WHERE tmdb_movie_id = {tmdb_id} LIMIT 1")
    row = cursor.fetchone()
    
    if row and row[0]:
        html = row[0]
        print(f"HTML Length: {len(html)}")
        
        # Test Parser
        reviews = parse_lb_reviews(html)
        print(f"Parser extracted {len(reviews)} reviews.")
        if reviews:
            print(f"Sample: {reviews[0]}")
            
    else:
        print("No HTML found for this ID.")
    
    conn.close()

if __name__ == "__main__":
    main()
