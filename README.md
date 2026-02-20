# MovieMeter 🎬

> **AI-Powered Movie Analytics Platform**  
> Predicts "Oscar Bait", measures audience trust gaps, and tracks hype decay using Snowflake & Machine Learning.

![MovieMeter Dashboard](img/moviemeter1.PNG)

## Overview

MovieMeter is a full-stack data application that ingests movie data from multiple sources (TMDB, Rotten Tomatoes, Letterboxd), processes it through a Snowflake data pipeline, and serves ML-driven insights via a FastAPI backend and Next.js frontend.

### Key Features
- **Trust Gap Analysis**: Detects divisive movies by comparing critic vs. audience scores.
- **Oscar Bait Predictor**: ML model (LightGBM + NLP) that predicts award potential based on metadata and plot summaries.
- **Creative Risk Score**: Quantifies how "risky" a project is based on budget, genre, and reception patterns.
- **Hype Decay**: Tracks how quickly social chatter fades after release.

---

## Architecture

```mermaid
graph TD
    subgraph "Data Ingestion (Airflow)"
        TMDB[TMDB API] -->|JSON| RAW[Snowflake RAW]
        RT[Rotten Tomatoes] -->|HTML| RAW
        LB[Letterboxd] -->|HTML| RAW
    end

    subgraph "Data Warehouse (Snowflake)"
        RAW -->|dbt / SQL| CLEAN[CLEAN Schema]
        CLEAN -->|Feature Eng| FEATURES[FEATURES Schema]
        FEATURES -->|Inference| SERVE[SERVE Schema]
    end

    subgraph "Machine Learning"
        CLEAN -->|Training Data| AutoML[Scikit-Learn / LightGBM]
        AutoML -->|Model Artifacts| S3[Model Registry]
        S3 -->|Load| API
    end

    subgraph "Application"
        API[FastAPI Backend] -->|Query| SERVE
        UI[Next.js Frontend] -->|Fetch| API
    end
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Frontend** | Next.js 14, Tailwind CSS, Framer Motion, Shadcn UI |
| **Backend** | Python, FastAPI, Pydantic |
| **Database** | Snowflake Data Cloud |
| **Orchestration** | Apache Airflow (Docker) |
| **ML** | Scikit-Learn, LightGBM, TextBlob (Sentiment) |
| **Infrastructure** | Docker Compose |

---

## Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose
- Snowflake Account

### 1. Repository Setup
```bash
git clone https://github.com/yourusername/moviemeter.git
cd moviemeter
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# Windows
..\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

**Environment Variables**:
Create `backend/.env` based on `.env.example`:
```ini
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=MOVIEMETER
SNOWFLAKE_SCHEMA=SERVE
TMDB_API_KEY=your_tmdb_key
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

Create `frontend/.env.local`:
```ini
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 4. Running Locally

**Option A: All-in-one script (Windows)**
```powershell
.\launch_local.ps1
```

**Option B: Manual Start**
1. **Backend**: `uvicorn app.main:app --reload` (Port 8000)
2. **Frontend**: `npm run dev` (Port 3000)
3. **Airflow**: `cd infra && docker-compose up -d` (Port 8080)

---

## Data Pipeline

The pipeline is orchestrated by Airflow (`dags/ingest_weekly_movie_data.py`) and Python scripts (`scripts/`):

1. **Ingest**: Fetches raw JSON/HTML from APIs/Web into `RAW` schema.
2. **Transform**: `transform_data.py` normalizes raw data into `CLEAN` tables (Movies, Reviews, Credits).
3. **Features**: `compute_features.py` calculates derived metrics (Trust Gap, Sentiment) and writes to `SERVE.ML_FEATURES`.

## Machine Learning

Models are trained in `ml/training/` and artifacts are saved to `backend/app/ml/oscar_artifacts/`.

- **Oscar Bait Model**: Binary classifier using budget, runtime, genre, release date, and plot embeddings.
- **Sentiment Analysis**: TextBlob polarity on user reviews.

---

## License

MIT License.
