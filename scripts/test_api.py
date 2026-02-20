
import requests
import json

try:
    res = requests.get("http://localhost:8000/api/movies/now-playing")
    res.raise_for_status()
    data = res.json()
    
    print(f"Fetched {len(data)} movies.")
    if data:
        print("--- Sample Movie ML Data ---")
        print(f"Title: {data[0]['title']}")
        print(f"ML Features: {json.dumps(data[0].get('ml'), indent=2)}")
        
        # Check specific endpoint
        mid = data[0]['tmdb_id']
        print(f"\n--- Checking /movie/{mid}/trust-gap ---")
        res_gap = requests.get(f"http://localhost:8000/api/movie/{mid}/trust-gap")
        if res_gap.ok:
            print(res_gap.json())
        else:
            print(f"Failed: {res_gap.status_code}")
            
        print(f"\n--- Checking /movie/{mid}/oscar-bait ---")
        res_ob = requests.get(f"http://localhost:8000/api/movie/{mid}/oscar-bait")
        if res_ob.ok:
            print(res_ob.json())
            
        # Find a collection
        col_id = None
        for m in data:
            if m['tmdb']['collection_id']:
                col_id = m['tmdb']['collection_id']
                print(f"\nFound Collection ID: {col_id} (from {m['title']})")
                break
        
        if col_id:
            print(f"--- Checking /franchise/{col_id}/fatigue ---")
            res_fatigue = requests.get(f"http://localhost:8000/api/franchise/{col_id}/fatigue")
            if res_fatigue.ok:
                print(res_fatigue.json())
            else:
                print(f"Failed: {res_fatigue.status_code}")
        else:
            print("\nNo collection found in top 50 movies to test fatigue endpoint.")

except Exception as e:
    print(e)
