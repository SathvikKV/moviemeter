import snowflake.connector
import os
import sys
import argparse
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

def delete_movie(movie_id):
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    
    try:
        print(f"--- Deleting Movie ID: {movie_id} ---")
        
        # 1. Check if it exists and get title (for confirmation logging)
        cursor.execute("SELECT TITLE FROM CLEAN.MOVIES WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        res = cursor.fetchone()
        title = res[0] if res else "Unknown Title"
        print(f"Found Movie: {title}")
        
        # 2. RAW Layer
        print("Deleting from RAW layer...")
        cursor.execute("DELETE FROM RAW.TMDB_MOVIE_JSON WHERE tmdb_movie_id = %s", (movie_id,))
        cursor.execute("DELETE FROM RAW.TMDB_CREDITS_JSON WHERE tmdb_movie_id = %s", (movie_id,))
        cursor.execute("DELETE FROM RAW.RT_MOVIE_HTML_SNAPSHOTS WHERE tmdb_movie_id = %s", (movie_id,))
        cursor.execute("DELETE FROM RAW.LB_MOVIE_HTML_SNAPSHOTS WHERE tmdb_movie_id = %s", (movie_id,))
        
        # 3. CLEAN Layer
        print("Deleting from CLEAN layer...")
        cursor.execute("DELETE FROM CLEAN.MOVIES WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        cursor.execute("DELETE FROM CLEAN.CREDITS WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        cursor.execute("DELETE FROM CLEAN.PRODUCTION_COMPANIES WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        cursor.execute("DELETE FROM CLEAN.RT_REVIEWS WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        cursor.execute("DELETE FROM CLEAN.LB_REVIEWS WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        
        # 4. SERVE Layer
        print("Deleting from SERVE layer...")
        cursor.execute("DELETE FROM SERVE.MOVIE_SUMMARY WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        cursor.execute("DELETE FROM SERVE.ML_FEATURES WHERE TMDB_MOVIE_ID = %s", (movie_id,))
        
        conn.commit()
        print(f"Successfully deleted movie {movie_id} ({title}) from all layers.")
        
    except Exception as e:
        print(f"Error deleting movie: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def list_movies(search_term=None):
    conn = get_snowflake_conn()
    cursor = conn.cursor()
    try:
        if search_term:
            query = f"SELECT TMDB_MOVIE_ID, TITLE FROM CLEAN.MOVIES WHERE TITLE ILIKE '%{search_term}%' LIMIT 20"
        else:
            query = "SELECT TMDB_MOVIE_ID, TITLE FROM CLEAN.MOVIES LIMIT 20"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        print("\n--- Found Movies ---")
        for row in rows:
            print(f"ID: {row[0]} | Title: {row[1]}")
        print("--------------------\n")
            
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Delete a movie from Snowflake.")
    parser.add_argument("--id", type=int, help="The TMDB Movie ID to delete.")
    parser.add_argument("--search", type=str, help="Search for a movie by title to find its ID.")
    
    args = parser.parse_args()
    
    if args.search:
        list_movies(args.search)
    elif args.id:
        confirm = input(f"Are you sure you want to delete movie ID {args.id} from ALL layers? (y/n): ")
        if confirm.lower() == 'y':
            delete_movie(args.id)
        else:
            print("Operation cancelled.")
    else:
        print("Please provide --id to delete or --search to find a movie.")
        print("Example: python scripts/delete_movie.py --search 'Batman'")
        print("Example: python scripts/delete_movie.py --id 12345")
