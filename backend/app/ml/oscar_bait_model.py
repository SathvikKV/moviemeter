"""
Oscar Bait ML Model Service Layer
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix
from typing import Dict, List, Optional

class OscarBaitPredictor:
    """
    Loads and runs the trained Oscar Bait model for predicting nomination probability.
    """
    
    def __init__(self, artifacts_dir=None):
        if artifacts_dir is None:
            # Default to the oscar_artifacts directory in the same folder as this file
            base_dir = os.path.dirname(__file__)
            artifacts_dir = os.path.join(base_dir, "oscar_artifacts")
        
        self.model = joblib.load(os.path.join(artifacts_dir, "best_model.joblib"))
        self.tfidf = joblib.load(os.path.join(artifacts_dir, "tfidf.joblib"))
        
        with open(os.path.join(artifacts_dir, "training_metadata.json"), 'r', encoding='utf-8') as f:
            self.meta = json.load(f)
        
        self.feature_cols = self.meta["feature_cols_structured"]
        self.prestige_companies = [
            "A24",
            "Searchlight",
            "Focus Features",
            "Sony Pictures Classics",
            "Warner Bros.",
            "Universal Pictures",
            "Paramount Pictures",
        ]
    
    def _build_features(self, movie_data: Dict) -> pd.DataFrame:
        """
        Build feature row from movie data dict.
        
        Expected keys in movie_data:
        - title: str
        - overview: str
        - release_date: str (YYYY-MM-DD)
        - runtime: int (minutes)
        - budget: float
        - revenue: float
        - vote_count: int
        - genres: List[str] (e.g., ["Drama", "History"])
        - top_cast: List[str] (actor names)
        - directors: List[str] (director names)
        - writers: List[str] (writer names)
        - production_companies: List[str] (company names)
        """
        
        def safe_len(x):
            return len(x) if isinstance(x, list) else 0
        
        def has_genre(gs, target):
            if not isinstance(gs, list):
                return 0
            return int(target in gs)
        
        def has_prestige(prod_list):
            if not isinstance(prod_list, list):
                return 0
            return int(any(pc in p for p in prod_list for pc in self.prestige_companies))
        
        # Log-transform numerical features
        log_budget = np.log1p(movie_data.get('budget') or 0)
        log_revenue = np.log1p(movie_data.get('revenue') or 0)
        log_vote_count = np.log1p(movie_data.get('vote_count') or 0)
        runtime_val = float(movie_data.get('runtime') or 0)
        
        # Extract release month for award season check
        release_date = movie_data.get('release_date')
        release_month = None
        if release_date:
            try:
                release_month = int(str(release_date)[:7].split("-")[1])
            except Exception:
                release_month = None
        
        is_award_season_release = int(release_month in (10, 11, 12)) if release_month else 0
        
        # Genre flags
        genres = movie_data.get('genres', [])
        is_drama = has_genre(genres, "Drama")
        is_history = has_genre(genres, "History")
        is_war = has_genre(genres, "War")
        
        # Cast/crew sizes
        cast_size = safe_len(movie_data.get('top_cast'))
        director_count = safe_len(movie_data.get('directors'))
        writer_count = safe_len(movie_data.get('writers'))
        
        # Prestige production check
        has_prestige_production = has_prestige(movie_data.get('production_companies'))
        
        # Build feature row
        row = {
            "tmdb_title": movie_data.get('title', ''),
            "overview": movie_data.get('overview') or "",
            "log_budget": log_budget,
            "log_revenue": log_revenue,
            "log_vote_count": log_vote_count,
            "runtime": runtime_val,
            "is_award_season_release": is_award_season_release,
            "is_drama": is_drama,
            "is_history": is_history,
            "is_war": is_war,
            "cast_size": cast_size,
            "director_count": director_count,
            "writer_count": writer_count,
            "has_prestige_production": has_prestige_production,
        }
        
        return pd.DataFrame([row])
    
    def predict(self, movie_data: Dict) -> Dict:
        """
        Predict Oscar Bait score for a movie.
        
        Returns:
            {
                "probability": float (0.0-1.0),
                "score": float (0.0-100.0),
                "factors": List[str] (top contributing factors)
            }
        """
        # Build features
        df = self._build_features(movie_data)
        
        # Create feature matrix (structured + text)
        X_struct = csr_matrix(df[self.feature_cols].fillna(0).astype(float).values)
        X_text = self.tfidf.transform(df["overview"].fillna(""))
        X = hstack([X_struct, X_text], format="csr")
        
        # Predict probability
        prob = float(self.model.predict_proba(X)[:, 1][0])
        score = 100.0 * prob
        
        # Extract top contributing factors
        factors = self._get_top_factors(df.iloc[0])
        
        return {
            "probability": round(prob, 4),
            "score": round(score, 2),
            "factors": factors
        }
    
    def _get_top_factors(self, row: pd.Series) -> List[str]:
        """
        Identify top contributing factors based on feature values.
        """
        factors = []
        
        if row['is_award_season_release']:
            factors.append("Award Season Release (Oct-Dec)")
        
        if row['is_drama'] or row['is_history'] or row['is_war']:
            genres = []
            if row['is_drama']: genres.append("Drama")
            if row['is_history']: genres.append("History")
            if row['is_war']: genres.append("War")
            factors.append(f"{'/'.join(genres)} Genre")
        
        if row['has_prestige_production']:
            factors.append("Prestige Production Company")
        
        if row['runtime'] > 120:
            factors.append(f"Long Runtime ({int(row['runtime'])} min)")
        
        if row['cast_size'] >= 3:
            factors.append(f"Strong Cast ({int(row['cast_size'])} leads)")
        
        # Return top 3-5 factors
        return factors[:5]
