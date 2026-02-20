import requests
import json

# Test Oscar Bait endpoint with a movie that has data
try:
    BASE_URL = "http://localhost:8000"
    movie_id = 1445363  # Use an existing TMDB ID from the database
    
    url = f"{BASE_URL}/api/movie/{movie_id}/oscar-bait"
    print(f"Testing: {url}")
    
    response = requests.get(url)
    print(f"\nStatus Code: {response.status_code}")
    
    if response.ok:
        data = response.json()
        print(f"\n{json.dumps(data, indent=2)}")
        
        print(f"\n✅ SUCCESS!")
        print(f"Probability: {data.get('probability')}")
        print(f"Factors: {', '.join(data.get('factors', []))}")
        print(f"Model: {data.get('model_version')}")
    else:
        print(f"\n❌ Error: {response.text}")
        
except Exception as e:
    print(f"\n❌ Exception: {e}")
    import traceback
    traceback.print_exc()
