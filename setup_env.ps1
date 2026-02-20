# Check if venv exists
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
}

# Activate venv
Write-Host "Activating virtual environment..."
.\venv\Scripts\Activate.ps1

# Install requirements
Write-Host "Installing dependencies..."
pip install -r backend/requirements.txt
pip install apache-airflow
pip install python-dotenv

Write-Host "Setup complete!"
