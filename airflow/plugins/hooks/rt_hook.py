from airflow.hooks.base import BaseHook
import requests
import hashlib

class RottenTomatoesHook(BaseHook):
    def __init__(self):
        super().__init__()
        self.base_url = "https://www.rottentomatoes.com"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

    def fetch_movie_page(self, slug):
        url = f"{self.base_url}/m/{slug}"
        response = requests.get(url, headers=self.headers)
        # 404s are expected for bad slugs, handle in operator
        return {
            "status_code": response.status_code,
            "html": response.text,
            "url": url,
            "checksum": hashlib.md5(response.text.encode('utf-8')).hexdigest()
        }

    def fetch_reviews_page(self, slug, is_critic=True):
        review_type = "reviews" if is_critic else "reviews?type=user"
        url = f"{self.base_url}/m/{slug}/{review_type}"
        response = requests.get(url, headers=self.headers)
        return {
             "status_code": response.status_code,
             "html": response.text,
             "url": url,
             "checksum": hashlib.md5(response.text.encode('utf-8')).hexdigest()
        }
