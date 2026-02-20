Write-Host "Launching MovieMeter Local Environment..."

# 0. Launch Airflow (Must use Docker on Windows)
Write-Host "Starting Airflow via Docker (Airflow cannot run natively on Windows)..."
Set-Location infra
Start-Process "docker-compose" -ArgumentList "up", "-d", "airflow-webserver", "airflow-scheduler" -NoNewWindow -Wait
Set-Location ..
Write-Host "Airflow launched at http://localhost:8080"

# 1. Launch Backend (Port 8001)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& {cd backend; ../venv/Scripts/activate; uvicorn app.main:app --reload --port 8000}"
Write-Host "Backend launched on Port 8000"

# 2. Launch Frontend (Port 3000)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& {cd frontend; Write-Host 'Starting Next.js Frontend...'; npm run dev}"
Write-Host "Frontend launched on Port 3000"

Write-Host "`nServices are launching in separate windows..."
Write-Host "To ingest data manually, run: venv\Scripts\python scripts\manual_ingest.py"
