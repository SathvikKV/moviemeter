-- Database: MOVIEMETER

CREATE DATABASE IF NOT EXISTS MOVIEMETER;
USE DATABASE MOVIEMETER;

-- Schemas
CREATE SCHEMA IF NOT EXISTS RAW;
CREATE SCHEMA IF NOT EXISTS CLEAN;
CREATE SCHEMA IF NOT EXISTS FEATURES;
CREATE SCHEMA IF NOT EXISTS MODELS;
CREATE SCHEMA IF NOT EXISTS SERVE;

-- ==========================================
-- RAW (Immutable Snapshots)
-- ==========================================

CREATE TABLE IF NOT EXISTS RAW.INGEST_RUNS (
    run_id STRING PRIMARY KEY,
    source STRING, -- tmdb | rt | lb
    run_ts TIMESTAMP,
    status STRING, -- SUCCESS | FAILED | PARTIAL
    notes STRING
);

CREATE TABLE IF NOT EXISTS RAW.RT_MOVIE_HTML_SNAPSHOTS (
    run_id STRING,
    rt_movie_slug STRING,
    fetch_ts TIMESTAMP,
    http_status INT,
    html STRING,
    etag STRING,
    checksum STRING
);

CREATE TABLE IF NOT EXISTS RAW.RT_REVIEWS_HTML_SNAPSHOTS (
    run_id STRING,
    rt_movie_slug STRING,
    review_type STRING, -- critic | audience
    page INT,
    fetch_ts TIMESTAMP,
    html STRING,
    checksum STRING
);

CREATE TABLE IF NOT EXISTS RAW.LB_MOVIE_HTML_SNAPSHOTS (
    run_id STRING,
    lb_film_slug STRING,
    fetch_ts TIMESTAMP,
    html STRING,
    checksum STRING
);

CREATE TABLE IF NOT EXISTS RAW.LB_USER_HTML_SNAPSHOTS (
    run_id STRING,
    lb_username STRING,
    fetch_ts TIMESTAMP,
    html STRING,
    checksum STRING
);

CREATE TABLE IF NOT EXISTS RAW.TMDB_MOVIE_JSON (
    run_id STRING,
    tmdb_movie_id INT,
    fetch_ts TIMESTAMP,
    payload VARIANT
);

CREATE TABLE IF NOT EXISTS RAW.TMDB_CREDITS_JSON (
    run_id STRING,
    tmdb_movie_id INT,
    fetch_ts TIMESTAMP,
    payload VARIANT
);

CREATE TABLE IF NOT EXISTS RAW.TMDB_RELEASES_JSON (
    run_id STRING,
    region STRING,
    fetch_ts TIMESTAMP,
    payload VARIANT
);

-- ==========================================
-- CLEAN (Normalized Business Tables)
-- ==========================================

CREATE TABLE IF NOT EXISTS CLEAN.MOVIES (
    movie_id STRING PRIMARY KEY, -- internal UUID
    tmdb_movie_id INT UNIQUE,
    title STRING,
    release_date DATE,
    runtime INT,
    genres ARRAY,
    original_language STRING,
    production_companies ARRAY,
    collection_id INT,
    tmdb_popularity FLOAT
);

CREATE TABLE IF NOT EXISTS CLEAN.PEOPLE (
    person_id STRING PRIMARY KEY, -- UUID
    tmdb_person_id INT UNIQUE,
    name STRING,
    known_for_department STRING
);

CREATE TABLE IF NOT EXISTS CLEAN.MOVIE_CREDITS (
    tmdb_movie_id INT,
    tmdb_person_id INT,
    role_type STRING, -- cast | crew
    job STRING, -- Director, Writer...
    character STRING, -- for cast
    billing_order INT
);

CREATE TABLE IF NOT EXISTS CLEAN.RT_SCORES_SNAPSHOTS (
    rt_movie_slug STRING,
    tmdb_movie_id INT,
    snapshot_date DATE,
    tomatometer INT,
    critic_review_count INT,
    audience_score INT,
    audience_rating_count INT
);

CREATE TABLE IF NOT EXISTS CLEAN.RT_CRITIC_REVIEWS (
    rt_movie_slug STRING,
    review_id STRING,
    critic_name STRING,
    publication STRING,
    review_date DATE,
    is_fresh BOOLEAN,
    review_text STRING,
    review_url STRING
);

CREATE TABLE IF NOT EXISTS CLEAN.LB_FILMS (
    lb_film_slug STRING,
    tmdb_movie_id INT,
    title STRING,
    year INT
);

CREATE TABLE IF NOT EXISTS CLEAN.LB_RATING_SNAPSHOTS (
    lb_film_slug STRING,
    tmdb_movie_id INT,
    snapshot_date DATE,
    avg_rating FLOAT,
    rating_count INT,
    hist_0_5 INT, -- Rating 0.5
    hist_1_0 INT, -- Rating 1.0
    hist_1_5 INT,
    hist_2_0 INT,
    hist_2_5 INT,
    hist_3_0 INT,
    hist_3_5 INT,
    hist_4_0 INT,
    hist_4_5 INT,
    hist_5_0 INT
);

CREATE TABLE IF NOT EXISTS CLEAN.LB_REVIEWS (
    lb_film_slug STRING,
    review_id STRING,
    review_date DATE,
    rating FLOAT,
    review_text STRING,
    username STRING
);

CREATE TABLE IF NOT EXISTS CLEAN.TMDB_FINANCIALS (
    tmdb_movie_id INT,
    budget BIGINT,
    revenue BIGINT
);

CREATE TABLE IF NOT EXISTS CLEAN.MOVIE_ID_MAP (
    tmdb_movie_id INT PRIMARY KEY,
    rt_movie_slug STRING,
    lb_film_slug STRING,
    match_confidence FLOAT,
    match_method STRING -- imdb_id | title_year | manual
);

-- ==========================================
-- FEATURES (Model-Ready)
-- ==========================================

CREATE TABLE IF NOT EXISTS FEATURES.MOVIE_BASE_FEATURES (
    tmdb_movie_id INT,
    asof_date DATE,
    runtime INT,
    genre_onehot VARIANT,
    language STRING,
    company_count INT,
    is_franchise BOOLEAN,
    entry_index INT,
    director_prior_rt_mean FLOAT,
    director_prior_lb_mean FLOAT,
    top_cast_prior_rt_mean FLOAT,
    top_cast_prior_lb_mean FLOAT,
    cast_star_power_proxy FLOAT
);

CREATE TABLE IF NOT EXISTS FEATURES.MOVIE_RECEPTION_FEATURES (
    tmdb_movie_id INT,
    asof_date DATE,
    rt_gap FLOAT, -- audience_score - tomatometer
    lb_vs_rt_audience_gap FLOAT,
    rating_entropy FLOAT,
    rating_polarization FLOAT
);

CREATE TABLE IF NOT EXISTS FEATURES.TEXT_EMBEDDINGS (
    entity_type STRING, -- rt_review | lb_review
    entity_id STRING,
    model_name STRING,
    embedding ARRAY, -- Vector/Array of Floats
    created_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS FEATURES.FRANCHISE_FEATURES (
    collection_id INT,
    tmdb_movie_id INT,
    entry_index INT,
    audience_drop_from_prev FLOAT,
    critic_drop_from_prev FLOAT,
    gap_change_from_prev FLOAT
);

CREATE TABLE IF NOT EXISTS FEATURES.PROFITABILITY_FEATURES (
    tmdb_movie_id INT,
    budget_log FLOAT,
    revenue_log FLOAT,
    roi_proxy FLOAT
);

-- ==========================================
-- MODELS
-- ==========================================

CREATE TABLE IF NOT EXISTS MODELS.MODEL_REGISTRY (
    model_name STRING,
    model_version STRING,
    trained_at TIMESTAMP,
    train_data_asof DATE,
    feature_set_version STRING,
    artifact_uri STRING,
    metrics VARIANT
);

CREATE TABLE IF NOT EXISTS MODELS.PREDICTIONS (
    model_name STRING,
    model_version STRING,
    tmdb_movie_id INT,
    scored_at TIMESTAMP,
    prediction FLOAT,
    prediction_label STRING,
    explanations VARIANT
);

-- ==========================================
-- SERVE (API Optimized)
-- ==========================================

CREATE TABLE IF NOT EXISTS SERVE.MOVIE_SUMMARY (
    tmdb_movie_id INT PRIMARY KEY,
    title STRING,
    release_date DATE,
    poster_url STRING,
    rt_tomatometer INT,
    rt_audience_score INT,
    lb_avg_rating FLOAT,
    roi_proxy FLOAT
);

CREATE TABLE IF NOT EXISTS SERVE.MOVIE_MODULE_OUTPUTS (
    tmdb_movie_id INT PRIMARY KEY,
    trust_gap_score FLOAT,
    trust_gap_label STRING,
    trust_gap_themes VARIANT,
    oscar_bait_prob FLOAT,
    hype_decay_class STRING,
    hype_decay_value FLOAT,
    fresh_prob FLOAT,
    profit_tier STRING
);
