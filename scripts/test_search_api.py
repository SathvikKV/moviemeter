import requests
import sys

def test_search(query):
    url = f"http://localhost:8000/api/movies/search"
    params = {'query': query}
    print(f"Testing Search URL: {url} with params: {params}")
    
    try:
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            movies = response.json()
            print(f"Success! Found {len(movies)} movies.")
            for m in movies:
                print(f"- {m['title']} (ID: {m['tmdb_id']})")
        else:
            print(f"Failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"Error connecting to backend: {e}")

if __name__ == "__main__":
    test_search("Substance")
    print("\n--- Testing Empty ---")
    test_search("   ")
    print("\n--- Testing Partial ---")
    test_search("subst")
