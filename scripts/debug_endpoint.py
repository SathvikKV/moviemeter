import requests
import sys

try:
    # Try the movie ID for The Substance
    movie_id = 933260
    url = f"http://localhost:8000/api/movie/{movie_id}/reviews"
    print(f"Testing {url}...")
    
    response = requests.get(url, timeout=5)
    
    if response.status_code == 200:
        reviews = response.json()
        print(f"Success! Found {len(reviews)} reviews.")
        if reviews:
            print(f"Sample: {reviews[0]}")
    else:
        print(f"Failed: {response.status_code} - {response.text}")
        
except Exception as e:
    print(f"Error connecting to backend: {e}")
    print("Is the backend server running?")
