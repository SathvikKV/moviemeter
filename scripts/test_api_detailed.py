import requests

try:
    r = requests.get('http://localhost:8000/api/movies/now-playing-simple')
    print(f"Status: {r.status_code}")
    if not r.ok:
        print(f"Error: {r.text}")
    else:
        data = r.json()
        print(f"Got {len(data)} movies")
        print(f"First movie: {data[0]}")
except Exception as e:
    print(f"Exception: {e}")
    import traceback
    traceback.print_exc()
