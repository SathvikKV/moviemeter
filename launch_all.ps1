# File: launch_all.ps1
# Description: Launch all MovieMeter components locally in separate windows

Write-Host "🚀 Launching MovieMeter Stack..." -ForegroundColor Cyan

# 1. Start Backend (FastAPI)
Write-Host "Starting Backend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; ..\venv\Scripts\activate; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

# 2. Start Frontend (Next.js)
Write-Host "Starting Frontend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"

# 3. Optional: Start Airflow (if using local docker)
# Write-Host "Starting Airflow..." -ForegroundColor Yellow
# Start-Process powershell -ArgumentList "-NoExit", "-Command", "docker-compose up"

Write-Host "✅ All services launched!" -ForegroundColor Cyan
Write-Host "Backend: http://localhost:8000/docs"
Write-Host "Frontend: http://localhost:3000"
