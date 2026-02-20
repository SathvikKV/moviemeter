def process_raw_credits(conn, cursor):
    """Extract cast/crew from TMDB JSON and populate CLEAN.CREDITS"""
    logger.info("Processing RAW TMDB JSON -> CLEAN.CREDITS...")
    
    query = """
    MERGE INTO CLEAN.CREDITS AS target
    USING (
        SELECT 
            m.payload:id::INT as tmdb_movie_id,
            ARRAY_AGG(DISTINCT c.value:name::STRING) WITHIN GROUP (ORDER BY c.index) as cast_list,
            ARRAY_AGG(DISTINCT d.value:name::STRING) as directors,
            ARRAY_AGG(DISTINCT w.value:name::STRING) as writers,
            m.fetch_ts
        FROM RAW.TMDB_MOVIE_JSON m,
        LATERAL FLATTEN(input => m.payload:credits:cast, OUTER => TRUE) c,
        LATERAL FLATTEN(input => m.payload:credits:crew, OUTER => TRUE) d,
        LATERAL FLATTEN(input => m.payload:credits:crew, OUTER => TRUE) w
        WHERE (d.value:job::STRING = 'Director' OR d.value IS NULL)
          AND (w.value:department::STRING = 'Writing' OR w.value IS NULL)
          AND c.index < 10  -- Top 10 cast only
        GROUP BY m.payload:id, m.fetch_ts
        QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY m.fetch_ts DESC) = 1
    ) AS source
    ON target.tmdb_movie_id = source.tmdb_movie_id
    WHEN MATCHED THEN
        UPDATE SET 
            cast = source.cast_list,
            directors = source.directors,
            writers = source.writers,
            fetch_ts = source.fetch_ts
    WHEN NOT MATCHED THEN
        INSERT (tmdb_movie_id, cast, directors, writers, fetch_ts)
        VALUES (source.tmdb_movie_id, source.cast_list, source.directors, source.writers, source.fetch_ts)
    """
    cursor.execute(query)
    logger.info("CLEAN.CREDITS updated.")
    
def process_raw_production_companies(conn, cursor):
    """Extract production companies from TMDB JSON and populate CLEAN.PRODUCTION_COMPANIES"""
    logger.info("Processing RAW TMDB JSON -> CLEAN.PRODUCTION_COMPANIES...")
    
    query = """
    MERGE INTO CLEAN.PRODUCTION_COMPANIES AS target
    USING (
        SELECT 
            m.payload:id::INT as tmdb_movie_id,
            ARRAY_AGG(pc.value:name::STRING) WITHIN GROUP (ORDER BY pc.index) as companies,
            m.fetch_ts
        FROM RAW.TMDB_MOVIE_JSON m,
        LATERAL FLATTEN(input => m.payload:production_companies, OUTER => TRUE) pc
        GROUP BY m.payload:id, m.fetch_ts
        QUALIFY ROW_NUMBER() OVER (PARTITION BY tmdb_movie_id ORDER BY m.fetch_ts DESC) = 1
    ) AS source
    ON target.tmdb_movie_id = source.tmdb_movie_id
    WHEN MATCHED THEN
        UPDATE SET 
            companies = source.companies,
            fetch_ts = source.fetch_ts
    WHEN NOT MATCHED THEN
        INSERT (tmdb_movie_id, companies, fetch_ts)
        VALUES (source.tmdb_movie_id, source.companies, source.fetch_ts)
    """
    cursor.execute(query)
    logger.info("CLEAN.PRODUCTION_COMPANIES updated.")
