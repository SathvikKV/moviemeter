from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from datetime import date

# Shared Models
class TmdbInfo(BaseModel):
    poster_url: Optional[str] = None
    collection_id: Optional[int] = None

class RtInfo(BaseModel):
    tomatometer: Optional[int] = None
    audience_score: Optional[int] = None
    asof: Optional[date] = None

class LbInfo(BaseModel):
    avg_rating: Optional[float] = None
    rating_count: Optional[int] = None
    asof: Optional[date] = None

class ProfitabilityInfo(BaseModel):
    roi_proxy: Optional[float] = None
    tier: Optional[str] = None

class MLFeatures(BaseModel):
    trust_gap: Optional[int] = None
    oscar_bait_score: Optional[float] = None
    creative_risk_score: Optional[float] = None

# /api/movie/{tmdb_id}
class MovieSummary(BaseModel):
    tmdb_id: int
    title: str
    release_date: Optional[date] = None
    runtime: Optional[int] = None
    genres: List[str] = []
    tmdb: TmdbInfo
    rt: RtInfo
    lb: LbInfo
    profitability: ProfitabilityInfo
    ml: Optional[MLFeatures] = None

# /api/movie/{tmdb_id}/trust-gap
class TrustGapResponse(BaseModel):
    score: int
    label: str
    gap: float
    themes: List[str]
    evidence: Dict[str, List[str]]
    model_version: str

# /api/movie/{tmdb_id}/oscar-bait
class Driver(BaseModel):
    feature: str
    impact: float

class OscarBaitResponse(BaseModel):
    probability: float
    drivers: List[Driver]
    model_version: str

# /api/movie/{tmdb_id}/hype-decay
class HypeDecayResponse(BaseModel):
    class_: str # 'class' is reserved
    decay: float
    early_window_days: int
    late_window_start_day: int
    model_version: str

    class Config:
        fields = {'class_': 'class'}

# /api/franchise/{collection_id}/fatigue
class FatigueEntry(BaseModel):
    tmdb_id: int
    entry_index: int
    fatigue_score: float

class FranchiseFatigueResponse(BaseModel):
    collection_id: int
    fatigue_index: int
    entries: List[FatigueEntry]
    model_version: str

# /api/person/{tmdb_person_id}/lift
class LiftScores(BaseModel):
    rt_points: float
    lb_points: float

class GenreLift(BaseModel):
    genre: str
    rt_points: float

class PersonLiftResponse(BaseModel):
    person_id: int
    name: str
    lift: LiftScores
    by_genre: List[GenreLift]
    model_version: str

# /api/upcoming
class UpcomingItem(BaseModel):
    tmdb_id: int
    title: str
    release_date: date
    fresh_prob: float
    model_version: str

class UpcomingResponse(BaseModel):
    asof: date
    items: List[UpcomingItem]

class Review(BaseModel):
    review_id: str
    reviewer: str
    rating: Optional[float]
    text: str
    sentiment: float
    date: date
