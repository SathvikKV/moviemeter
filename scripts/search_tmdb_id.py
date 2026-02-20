import os
import sys
from dotenv import load_dotenv
import requests

# Load env variables
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
env_path = os.path.join(project_root, "backend", ".env")
load_dotenv(env_path)

def search_tmdb(query):
    api_key = os.getenv("TMDB_API_KEY")
    if not api_key:
        print("Error: TMDB_API_KEY not found.")
        return

    url = f"https://api.themoviedb.org/3/search/movie"
    params = {
        "api_key": api_key,
        "query": query,
        "include_adult": "false"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        results = data.get('results', [])
        
        print(f"Found {len(results)} results for '{query}':")
        for m in results:
            print(f"- ID: {m['id']}, Title: {m['title']}, Date: {m.get('release_date')}")
            
    except Exception as e:
        print(f"Error fetching from TMDB: {e}")

if __name__ == "__main__":
    search_tmdb("The Substance")
