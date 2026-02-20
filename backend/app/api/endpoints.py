from fastapi import APIRouter, HTTPException, Depends
from typing import List
from datetime import date
from ..schemas.api_models import (
    MovieSummary, TrustGapResponse, OscarBaitResponse, HypeDecayResponse,
    FranchiseFatigueResponse, PersonLiftResponse, UpcomingResponse,
    TmdbInfo, RtInfo, LbInfo, ProfitabilityInfo, UpcomingItem, MLFeatures, Review
)

router = APIRouter()

# Mock Data Generators
def mock_movie_summary(tmdb_id: int):
    return MovieSummary(
        tmdb_id=tmdb_id,
        title="Fight Club",
        release_date=date(1999, 10, 15),
        runtime=139,
        genres=["Drama"],
        tmdb=TmdbInfo(poster_url="https://image.tmdb.org/t/p/w500/...", collection_id=None),
        rt=RtInfo(tomatometer=79, audience_score=96, asof=date(2026, 1, 12)),
        lb=LbInfo(avg_rating=4.3, rating_count=2000000, asof=date(2026, 1, 12)),
        profitability=ProfitabilityInfo(roi_proxy=1.6, tier="hit")
    )

from ..db.snowflake import execute_query_dict

@router.get("/movie/{tmdb_id}", response_model=MovieSummary)
def get_movie_summary(tmdb_id: int):
    query = """
    SELECT 
        ms.tmdb_movie_id,
        ms.title,
        ms.release_date,
        ms.poster_url,
        ms.rt_tomatometer,
        ms.rt_audience_score,
        ms.lb_avg_rating,
        ms.roi_proxy,
        ml.TRUST_GAP,
        ml.OSCAR_BAIT_SCORE,
        ml.CREATIVE_RISK_SCORE
    FROM SERVE.MOVIE_SUMMARY ms
    LEFT JOIN SERVE.ML_FEATURES ml ON ms.tmdb_movie_id = ml.tmdb_movie_id
    WHERE ms.tmdb_movie_id = %s
    """
    results = execute_query_dict(query, (tmdb_id,))
    
    if not results:
        raise HTTPException(status_code=404, detail="Movie not found")
        
    row = results[0]
    
    # Map DB row to API Schema
    return MovieSummary(
        tmdb_id=row['TMDB_MOVIE_ID'],
        title=row['TITLE'],
        release_date=row['RELEASE_DATE'],
        runtime=0, 
        genres=[],
        tmdb=TmdbInfo(poster_url=row['POSTER_URL'], collection_id=None),
        rt=RtInfo(tomatometer=row['RT_TOMATOMETER'], audience_score=row['RT_AUDIENCE_SCORE'], asof=date.today()),
        lb=LbInfo(avg_rating=row['LB_AVG_RATING'], rating_count=0, asof=date.today()),
        profitability=ProfitabilityInfo(roi_proxy=row['ROI_PROXY'], tier="unknown"),
        ml=MLFeatures(
            trust_gap=row.get('TRUST_GAP'),
            oscar_bait_score=row.get('OSCAR_BAIT_SCORE'),
            creative_risk_score=row.get('CREATIVE_RISK_SCORE')
        )
    )

# Simplified detail endpoint for frontend
@router.get("/movies/search", response_model=List[MovieSummary])
def search_movies(query: str, limit: int = 20):
    """
    Search for movies by title.
    """
    if not query or len(query.strip()) < 2:
        return []
        
    sanitized_query = f"%{query.strip()}%"
    
    # We need to compute/fetch the same fields as get_now_playing_movies
    # For simplicity, we'll join CLEAN and SERVE layers on the fly or just use CLEAN
    # But get_now_playing uses SERVE.ML_FEATURES for scores.
    
    # Ideally we use SERVE.MOVIE_SUMMARY + SERVE.ML_FEATURES
    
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
    
    results = execute_query_dict(sql, (sanitized_query, limit))
    
    movies = []
    for row in results:
        movies.append(MovieSummary(
            tmdb_id=row['TMDB_MOVIE_ID'],
            title=row['TITLE'],
            poster_url=row['POSTER_URL'] or "",
            ml=MLFeatures(
                trust_gap=row['TRUST_GAP'] or 0,
                oscar_bait_score=row['OSCAR_BAIT_SCORE'] or 0,
                creative_risk_score=row['CREATIVE_RISK_SCORE'] or 0
            )
        ))
    return movies

@router.get("/movie/{tmdb_id}/detail")
def get_movie_detail_simple(tmdb_id: int):
    """flat MovieDetail schema for frontend"""
    query = """
    SELECT 
        ms.tmdb_movie_id,
        ms.title,
        ms.release_date,
        ms.poster_url,
        ml.TRUST_GAP,
        ml.OSCAR_BAIT_SCORE,
        ml.CREATIVE_RISK_SCORE
    FROM SERVE.MOVIE_SUMMARY ms
    LEFT JOIN SERVE.ML_FEATURES ml ON ms.tmdb_movie_id = ml.tmdb_movie_id
    WHERE ms.tmdb_movie_id = %s
    """
    results = execute_query_dict(query, (tmdb_id,))
    
    if not results:
        raise HTTPException(status_code=404, detail="Movie not found")
        
    row = results[0]
    
    return {
        "tmdb_id": row['TMDB_MOVIE_ID'],
        "title": row['TITLE'],
        "release_date": row['RELEASE_DATE'].isoformat() if row.get('RELEASE_DATE') else None,
        "poster_url": row.get('POSTER_URL') or "",
        "backdrop_url": row.get('POSTER_URL') or "",  # Using poster as backdrop for now
        "overview": "A compelling story.", # Placeholder
        "genres": ["Drama"], # Placeholder
        "runtime": 120, # Placeholder
        "cast": [],  # TODO: Add cast table join
        "ml": {
            "trust_gap": row.get('TRUST_GAP') or 0,
            "oscar_bait_score": row.get('OSCAR_BAIT_SCORE') or 0.0,
            "creative_risk_score": row.get('CREATIVE_RISK_SCORE') or 0.0
        }
    }

# ... (API endpoints)

@router.get("/movies/now-playing", response_model=List[MovieSummary])
def get_now_playing_movies():
    """
    Fetch the top 50 'Now Playing' movies from Snowflake.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    query = """
    SELECT 
        TMDB_MOVIE_ID, TITLE, RELEASE_DATE, POSTER_URL, RT_TOMATOMETER AS TOMATOMETER, RT_AUDIENCE_SCORE AS AUDIENCE_SCORE,
        TRUST_GAP, OSCAR_BAIT_SCORE, ROI_PROXY
    FROM SERVE.MOVIE_SUMMARY
    ORDER BY RELEASE_DATE DESC
    LIMIT 50
    """
    results = execute_query_dict(query)
    
    movies = []
    for row in results:
        movies.append(MovieSummary(
            tmdb_id=row['TMDB_MOVIE_ID'],
            title=row['TITLE'],
            release_date=row['RELEASE_DATE'],
            runtime=0, 
            genres=[],
            tmdb=TmdbInfo(poster_url=row['POSTER_URL'], collection_id=None),
            rt=RtInfo(tomatometer=row['TOMATOMETER'], audience_score=row['AUDIENCE_SCORE'], asof=date.today()),
            lb=LbInfo(avg_rating=0.0, rating_count=0, asof=date.today()),
            profitability=ProfitabilityInfo(roi_proxy=row['ROI_PROXY'], tier="unknown"),
            ml=MLFeatures(
                trust_gap=row.get('TRUST_GAP'),
                oscar_bait_score=row.get('OSCAR_BAIT_SCORE'),
                creative_risk_score=None
            )
        ))
        
    logger.info(f"Returning {len(movies)} movies")
    return movies

# Simplified endpoint for frontend compatibility
@router.get("/movies/now-playing-simple")
def get_now_playing_simple():
    """
    Simplified response matching frontend Movie interface:
    { tmdb_id, title, poster_url, ml: { trust_gap, oscar_bait_score, creative_risk_score } }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        query = """
        SELECT 
            ms.tmdb_movie_id,
            ms.title,
            ms.poster_url,
            ml.TRUST_GAP,
            ml.OSCAR_BAIT_SCORE,
            ml.CREATIVE_RISK_SCORE
        FROM SERVE.MOVIE_SUMMARY ms
        LEFT JOIN SERVE.ML_FEATURES ml ON ms.tmdb_movie_id = ml.tmdb_movie_id
        ORDER BY ms.release_date DESC
        LIMIT 50
        """
        logger.info("Executing query...")
        results = execute_query_dict(query)
        logger.info(f"Got {len(results)} results")
        
        movies = []
        for row in results:
            movies.append({
                "tmdb_id": row['TMDB_MOVIE_ID'],
                "title": row['TITLE'],
                "poster_url": row['POSTER_URL'],
                "ml": {
                    "trust_gap": row.get('TRUST_GAP') or 0,
                    "oscar_bait_score": row.get('OSCAR_BAIT_SCORE') or 0.0,
                    "creative_risk_score": row.get('CREATIVE_RISK_SCORE') or 0.0
                }
            })
        
        logger.info(f"Returning {len(movies)} movies")
        return movies
    except Exception as e:
        logger.error(f"Error in get_now_playing_simple: {e}")
        logger.exception(e)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/movie/{tmdb_id}/trust-gap", response_model=TrustGapResponse)
def get_trust_gap(tmdb_id: int):
    query = """
    SELECT 
        ml.TRUST_GAP,
        rt.CONSENSUS
    FROM SERVE.ML_FEATURES ml
    LEFT JOIN CLEAN.RT_REVIEWS rt ON ml.TMDB_MOVIE_ID = rt.TMDB_MOVIE_ID
    WHERE ml.TMDB_MOVIE_ID = %s
    """
    results = execute_query_dict(query, (tmdb_id,))
    
    if not results:
        # Fallback or 404
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    row = results[0]
    gap = row['TRUST_GAP'] if row['TRUST_GAP'] is not None else 0
    
    # Logic to derive label
    label = "Balanced"
    if gap > 20: label = "Divisive"
    if gap > 40: label = "Polarizing"
    
    return TrustGapResponse(
        score=int(100 - gap), # Simple inverse score
        label=label,
        gap=float(gap),
        themes=["general"], # Placeholder for NLP themes
        evidence={
            "critics_consensus": [row['CONSENSUS'] or "No consensus available."]
        },
        model_version="trustgap_v1_snow"
    )

@router.get("/movie/{tmdb_id}/oscar-bait")
def get_oscar_bait(tmdb_id: int):
    """
    Get Oscar Bait prediction using trained ML model.
    Falls back to heuristic if data is incomplete.
    """
    from ..ml.oscar_bait_model import OscarBaitPredictor
    import logging
    
    logger = logging.getLogger(__name__)
    
    # Fetch movie data from Snowflake
    query = """
    SELECT 
        ms.TITLE,
        ms.OVERVIEW,
        ms.RELEASE_DATE,
        ms.RUNTIME,
        ms.BUDGET,
        ms.REVENUE,
        ms.VOTE_COUNT,
        ms.GENRES
    FROM CLEAN.MOVIES ms
    WHERE ms.TMDB_MOVIE_ID = %s
    """
    
    results = execute_query_dict(query, (tmdb_id,))
    if not results:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    row = results[0]
    
    # Parse genres array (Snowflake ARRAY returns as string or list)
    genres = row.get('GENRES') or []
    if isinstance(genres, str):
        try:
            import json
            genres = json.loads(genres)
        except:
            genres = []
            
    # Extract genre names from nested structure if needed
    if genres and isinstance(genres[0], dict):
        genres = [g.get('name', '') for g in genres]
    
    #Build movie data dict for ML model
    movie_data = {
        'title': row['TITLE'],
        'overview': row.get('OVERVIEW'),
        'release_date': str(row.get('RELEASE_DATE')) if row.get('RELEASE_DATE') else None,
        'runtime': row.get('RUNTIME'),
        'budget': row.get('BUDGET'),
        'revenue': row.get('REVENUE'),
        'vote_count': row.get('VOTE_COUNT'),
        'genres': genres,
        'top_cast': [],  # TODO: Join with CREDITS table when available
        'directors': [],  # TODO: Join with CREDITS table
        'writers': [],    # TODO: Join with CREDITS table
        'production_companies': []  # TODO: Join with PRODUCTION_COMPANIES table
    }
    
    # Try ML prediction
    try:
        predictor = OscarBaitPredictor()
        prediction = predictor.predict(movie_data)
        
        return {
            "probability": prediction['probability'],
            "factors": prediction['factors'],
            "model_version": "logreg_C_4_sigmoid"
        }
    except Exception as e:
        logger.error(f"ML prediction failed for movie {tmdb_id}: {e}")
        # Fallback to simple heuristic
        prob = 0.5 if row.get('RUNTIME', 0) > 120 else 0.3
        return {
            "probability": prob,
            "factors": ["Heuristic fallback (incomplete data)"],
            "model_version": "fallback_heuristic"
        }

@router.get("/movie/{tmdb_id}/hype-decay", response_model=HypeDecayResponse)
def get_hype_decay(tmdb_id: int):
    # Still mock as we need daily snapshots logic
    return HypeDecayResponse(
        **{"class": "steady"}, 
        decay=0.1,
        early_window_days=7,
        late_window_start_day=30,
        model_version="v0_mock"
    )

@router.get("/franchise/{collection_id}/fatigue", response_model=FranchiseFatigueResponse)
def get_franchise_fatigue(collection_id: int):
    # Query all movies in this collection from CLEAN.MOVIES
    query = """
    SELECT 
        TMDB_MOVIE_ID,
        TITLE,
        RELEASE_DATE,
        RT_AUDIENCE_SCORE
    FROM CLEAN.MOVIES m
    LEFT JOIN CLEAN.RT_REVIEWS rt ON m.TMDB_MOVIE_ID = rt.TMDB_MOVIE_ID
    WHERE COLLECTION_ID = %s
    ORDER BY RELEASE_DATE ASC
    """
    results = execute_query_dict(query, (collection_id,))
    
    entries = []
    for idx, row in enumerate(results):
        # Naive fatigue: inverse of audience score? or just raw score?
        # Let's say fatigue = 100 - audience_score
        score = row['RT_AUDIENCE_SCORE'] or 50
        fatigue = 100 - score
        
        entries.append(FatigueEntry(
            tmdb_id=row['TMDB_MOVIE_ID'],
            entry_index=idx + 1,
            fatigue_score=float(fatigue)
        ))
        
    avg_fatigue = sum(e.fatigue_score for e in entries) / len(entries) if entries else 0
    
    return FranchiseFatigueResponse(
        collection_id=collection_id,
        fatigue_index=int(avg_fatigue),
        entries=entries,
        model_version="fatigue_v1_snow"
    )

@router.get("/person/{tmdb_person_id}/lift", response_model=PersonLiftResponse)
def get_person_lift(tmdb_person_id: int):
    # Need cast table for this. Keeping mock.
    return PersonLiftResponse(
        person_id=tmdb_person_id,
        name="Actor Name",
        lift={"rt_points": 5.0, "lb_points": 0.2},
        by_genre=[],
        model_version="mock"
    )

@router.get("/upcoming", response_model=UpcomingResponse)
def get_upcoming():
    return UpcomingResponse(
        asof=date(2026, 1, 13),
        items=[
            UpcomingItem(
                tmdb_id=777,
                title="Upcoming Hit",
                release_date=date(2026, 3, 1),
                fresh_prob=0.58,
                model_version="fresh_v1"
            )
        ]
    )

@router.get("/movie/{tmdb_id}/reviews", response_model=List[Review])
def get_movie_reviews(tmdb_id: int):
    query = """
    SELECT 
        REVIEW_ID,
        REVIEWER_NAME,
        RATING_VAL,
        REVIEW_TEXT,
        SENTIMENT_SCORE,
        FETCH_TS
    FROM CLEAN.LB_REVIEWS_INDIVIDUAL
    WHERE TMDB_MOVIE_ID = %s
    ORDER BY FETCH_TS DESC
    LIMIT 50
    """
    results = execute_query_dict(query, (str(tmdb_id),))
    
    reviews = []
    for row in results:
        reviews.append(Review(
            review_id=row['REVIEW_ID'],
            reviewer=row['REVIEWER_NAME'],
            rating=row.get('RATING_VAL'),
            text=row['REVIEW_TEXT'],
            sentiment=row.get('SENTIMENT_SCORE') or 0.0,
            date=row['FETCH_TS'].date()
        ))
        
    return reviews
