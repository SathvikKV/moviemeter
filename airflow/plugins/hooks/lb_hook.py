from airflow.hooks.base import BaseHook
import requests
import hashlib

class LetterboxdHook(BaseHook):
    def __init__(self, mode='scraper'):
        super().__init__()
        self.mode = mode
        self.base_url = "https://letterboxd.com"
        self.headers = {
             "User-Agent": "Mozilla/5.0 (compatible; MovieMeterBot/1.0)"
        }

    def fetch_film_page(self, slug):
        if self.mode == 'scraper':
            return self._scrape_film_page(slug)
        else:
            raise NotImplementedError("API mode not yet implemented")

    def _scrape_film_page(self, slug):
        url = f"{self.base_url}/film/{slug}/"
        response = requests.get(url, headers=self.headers)
        return {
            "status_code": response.status_code,
            "html": response.text,
            "url": url,
            "checksum": hashlib.md5(response.text.encode('utf-8')).hexdigest()
        }
