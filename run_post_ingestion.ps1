
Write-Host "Waiting for Ingestion to finish first..."
# In reality, user runs this AFTER ingestion

Write-Host "1. Transforming Data (RAW -> CLEAN -> SERVE)..."
& venv\Scripts\python scripts\transform_data.py

Write-Host "2. Computing ML Features (CLEAN -> SERVE.ML_FEATURES)..."
& venv\Scripts\python scripts\compute_features.py

Write-Host "Pipeline Complete! Check /api/movies/now-playing for new ML data."
