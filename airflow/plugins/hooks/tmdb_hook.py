from airflow.hooks.base import BaseHook
import requests
import time
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path="../../../backend/.env")

class TmdbHook(BaseHook):
    def __init__(self, conn_id='tmdb_default'):
        super().__init__()
        self.conn_id = conn_id
        # Use Airflow connection in production
        self.api_key = os.getenv("TMDB_API_KEY") 
        self.base_url = "https://api.themoviedb.org/3"

    def get_api_key(self):
        return self.api_key

    def _get(self, endpoint, params=None):
        if params is None:
            params = {}
        params['api_key'] = self.get_api_key()
        
        url = f"{self.base_url}/{endpoint}"
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()

    def get_movie_details(self, tmdb_id):
        return self._get(f"movie/{tmdb_id}")

    def get_movie_credits(self, tmdb_id):
        return self._get(f"movie/{tmdb_id}/credits")

    def get_now_playing(self, page=1):
        return self._get("movie/now_playing", params={"page": page})
