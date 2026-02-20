import requests
import snowflake.connector
import os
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
        schema=os.getenv("SNOWFLAKE_SCHEMA", "CLEAN")
    )

def main():
    print("Connecting to Snowflake to get a valid movie ID...")
    try:
        conn = get_snowflake_conn()
        cur = conn.cursor()
        cur.execute("SELECT TMDB_MOVIE_ID, TITLE FROM CLEAN.MOVIES LIMIT 1")
        row = cur.fetchone()
        conn.close()
        
        if not row:
            print("❌ No movies found in CLEAN.MOVIES yet.")
            return

        movie_id, title = row
        print(f"Testing API for movie: {title} (ID: {movie_id})")
        
        url = f"http://localhost:8000/api/movie/{movie_id}/oscar-bait"
        print(f"Calling: {url}")
        
        try:
            resp = requests.get(url)
            if resp.status_code == 200:
                data = resp.json()
                print("✅ API Response Success:")
                print(data)
                
                if data.get('model_version') == 'logreg_C_4_sigmoid':
                     print("✅ Valid Model Version used.")
                else:
                     print(f"⚠️ Warning: Model version is {data.get('model_version')}")
                     
            else:
                print(f"❌ API Error {resp.status_code}: {resp.text}")
        except Exception as e:
            print(f"❌ Request failed: {e}")
            print("Is the backend running? (It might be off if you haven't launched it)")

    except Exception as e:
        print(f"❌ Database error: {e}")

if __name__ == "__main__":
    main()
