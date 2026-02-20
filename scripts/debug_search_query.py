import sys
import os
from dotenv import load_dotenv

# Setup path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.append(os.path.join(project_root, "backend"))
load_dotenv(os.path.join(project_root, "backend", ".env"))

from app.db.snowflake import execute_query_dict

from app.schemas.api_models import MovieSummary, MLScores

def test_search_query():
    query = "Substance"
    limit = 20
    sanitized_query = f"%{query.strip()}%"
    
    sql = """
    SELECT 
        m.TMDB_MOVIE_ID,
        m.TITLE,
        m.POSTER_URL,
        COALESCE(ml.TRUST_GAP, 0) as TRUST_GAP,
        COALESCE(ml.OSCAR_BAIT_SCORE, 0) as OSCAR_BAIT_SCORE,
        COALESCE(ml.CREATIVE_RISK_SCORE, 0) as CREATIVE_RISK_SCORE
    FROM CLEAN.MOVIES m
    LEFT JOIN SERVE.ML_FEATURES ml ON m.TMDB_MOVIE_ID = ml.TMDB_MOVIE_ID
    WHERE m.TITLE ILIKE %s
    ORDER BY m.RELEASE_DATE DESC NULLS LAST
    LIMIT %s
    """
    
    print(f"Running query with params: {sanitized_query}, {limit}")
    try:
        results = execute_query_dict(sql, (sanitized_query, limit))
        print(f"Success! Found {len(results)} rows.")
        for row in results:
            print(f"Row: {row}")
            try:
                ms = MovieSummary(
                    tmdb_id=row['TMDB_MOVIE_ID'],
                    title=row['TITLE'],
                    poster_url=row['POSTER_URL'] or "",
                    ml=MLScores(
                        trust_gap=float(row['TRUST_GAP'] or 0),
                        oscar_bait_score=float(row['OSCAR_BAIT_SCORE'] or 0),
                        creative_risk_score=float(row['CREATIVE_RISK_SCORE'] or 0)
                    )
                )
                print(f"Pydantic Model created: {ms}")
            except Exception as e:
                print(f"Pydantic Error: {e}")
                
    except Exception as e:
        print(f"Error executing query: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_search_query()
