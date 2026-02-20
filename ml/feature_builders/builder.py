
import os
import pandas as pd
import snowflake.connector
from dotenv import load_dotenv

# Load env variables if not already loaded
load_dotenv("backend/.env")

class FeatureBuilder:
    def __init__(self, asof_date):
        self.asof_date = asof_date
        self.conn = self._get_snowflake_conn()

    def _get_snowflake_conn(self):
        return snowflake.connector.connect(
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            account=os.getenv("SNOWFLAKE_ACCOUNT"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
            database=os.getenv("SNOWFLAKE_DATABASE", "MOVIEMETER"),
            schema=os.getenv("SNOWFLAKE_SCHEMA", "CLEAN") # Query CLEAN layer
        )

    def fetch_base_features(self):
        """
        Fetches basic movie metadata features from CLEAN.MOVIES
        """
        print(f"Fetching base features for asof_date: {self.asof_date}")
        query = """
        SELECT 
            TMDB_MOVIE_ID,
            TITLE,
            RELEASE_DATE,
            DATEDIFF('day', RELEASE_DATE, TO_DATE(%s)) as DAYS_SINCE_RELEASE
        FROM CLEAN.MOVIES
        """
        return pd.read_sql(query, self.conn, params=[self.asof_date])

    def fetch_reception_features(self):
        """
        Fetches reception features (gaps, entropy)
        """
        print("Fetching reception features...")
        query = """
        SELECT 
            m.TMDB_MOVIE_ID,
            rt.TOMATOMETER,
            rt.AUDIENCE_SCORE,
            diff_days(rt.FETCH_TS, TO_DATE(%s)) as RT_AGE_DAYS,
            lb.AVG_RATING,
            lb.RATING_COUNT,
            diff_days(lb.FETCH_TS, TO_DATE(%s)) as LB_AGE_DAYS
        FROM CLEAN.MOVIES m
        LEFT JOIN CLEAN.RT_REVIEWS rt ON m.TMDB_MOVIE_ID = rt.TMDB_MOVIE_ID
        LEFT JOIN CLEAN.LB_REVIEWS lb ON m.TMDB_MOVIE_ID = lb.TMDB_MOVIE_ID
        """
        # Note: using DATEDIFF in Snowflake
        query = """
        SELECT 
            m.TMDB_MOVIE_ID,
            rt.TOMATOMETER,
            rt.AUDIENCE_SCORE,
            lb.AVG_RATING,
            lb.RATING_COUNT
        FROM CLEAN.MOVIES m
        LEFT JOIN CLEAN.RT_REVIEWS rt ON m.TMDB_MOVIE_ID = rt.TMDB_MOVIE_ID
        LEFT JOIN CLEAN.LB_REVIEWS lb ON m.TMDB_MOVIE_ID = lb.TMDB_MOVIE_ID
        """
        return pd.read_sql(query, self.conn)

    def build_training_set(self, target_label_col=None):
        """
        Joins features and calculates the target 'trust_gap'.
        """
        base = self.fetch_base_features()
        reception = self.fetch_reception_features()
        
        # Join
        df = pd.merge(base, reception, on='TMDB_MOVIE_ID', how='inner')
        
        # Feature Engineering: Trust Gap
        # Trust Gap = |Critic - Audience|
        # Filter where we have both scores
        df = df.dropna(subset=['TOMATOMETER', 'AUDIENCE_SCORE'])
        
        df['TRUST_GAP'] = abs(df['TOMATOMETER'] - df['AUDIENCE_SCORE'])
        
        print(f"Built training set with {len(df)} rows.")
        return df
