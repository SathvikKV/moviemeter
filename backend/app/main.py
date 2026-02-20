from fastapi import FastAPI
from .api import endpoints
from dotenv import load_dotenv
import os

# Load env - check multiple possible paths
import os
from pathlib import Path

# Try backend/.env first (if running from project root), then .env (if in backend dir)
env_path = Path("backend/.env") if Path("backend/.env").exists() else Path(".env")
load_dotenv(env_path)

app = FastAPI(title="MovieMeter API", version="0.1.0")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set to frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(endpoints.router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Welcome to MovieMeter API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
