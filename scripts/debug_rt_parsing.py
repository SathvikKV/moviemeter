import snowflake.connector
import os
import sys
from dotenv import load_dotenv

# Load env variables
load_dotenv("backend/.env")

# Import parser
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from parsers import parse_rt_html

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
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    print("Fetching one RT HTML snapshot...")
    # Get a row that might be problematic or just any row
    cursor.execute("SELECT tmdb_movie_id, rt_movie_slug, html FROM RAW.RT_MOVIE_HTML_SNAPSHOTS WHERE html IS NOT NULL LIMIT 1")
    row = cursor.fetchone()
    
    if not row:
        print("No HTML found in RAW.RT_MOVIE_HTML_SNAPSHOTS")
        return

    mid, slug, html = row
    print(f"Analyzing Movie ID: {mid}, Slug: {slug}")
    print(f"HTML Length: {len(html)}")
    
    # Try parsing
    parsed = parse_rt_html(html)
    print("Parsed Result:", parsed)
    
    # Debug checks
    if parsed['tomatometer'] is None:
        print("\n--- HTML Snippet (First 1000 chars) ---")
        print(html[:1000])
        print("\n--- HTML Search for 'score-board' ---")
        if 'score-board' in html:
            print("Found <score-board> tag in string.")
            # find the line with score-board
            for line in html.split('\n'):
                if 'score-board' in line:
                    print(f"Line: {line.strip()}")
        else:
            print("Did NOT find <score-board> tag in string.")
            
        print("\n--- HTML Search for 'tomatometerscore' ---")
        if 'tomatometerscore' in html:
             print("Found 'tomatometerscore' attribute.")
        else:
             print("Did NOT find 'tomatometerscore' attribute.")
             
    conn.close()

if __name__ == "__main__":
    main()
