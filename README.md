# 🌦️ Weather Forecasting & Extreme Event Detection System

![Python 3.13](https://img.shields.io/badge/Python-3.13-blue)
![PyTorch 2.9](https://img.shields.io/badge/PyTorch-2.9-orange)
![FastAPI 2.0](https://img.shields.io/badge/FastAPI-2.0-green)
![React 18.3](https://img.shields.io/badge/React-18.3-cyan)
![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-blue)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)

Advanced LSTM-based weather forecasting system with extreme event detection for Moroccan cities. Features React frontend, FastAPI backend, and PostgreSQL persistence.

## ✨ Key Features

- 🤖 **LSTM Neural Network** - 58,993 parameters, MAE 1.48°C
- ⚡ **6 Event Types** - Heat waves, droughts, floods, wind, visibility
- 🎨 **Modern UI** - Glass morphism design with interactive charts
- 🔧 **FastAPI Backend** - REST API with automatic documentation
- 🗄️ **PostgreSQL Database** - Forecast history and event tracking
- 🐳 **Docker Ready** - Complete stack with docker-compose

## 🚀 Quick Start (5 Minutes)

```bash
# 1. Navigate to project
cd C:\Users\Khadi\projet_kulxi

# 2. Configure environment
copy .env.example .env
notepad .env  # Set secure passwords

# 3. Start all services
docker-compose up -d

# 4. Test deployment
python test_deployment.py
```

**Access:**
- Frontend: http://localhost
- API Docs: http://localhost:8000/docs
- Database: localhost:5432

See [QUICKSTART.md](QUICKSTART.md) for detailed setup.

## 📊 System Architecture

```
Frontend (React 18.3) → Nginx → FastAPI 2.0 → PostgreSQL 16
    ↓                              ↓
Charts & Alerts          LSTM Model + Event Detection
```

## Project Overview

This repo is split into three main layers:

- `backend/` - Backend service code (planned authentication, business logic)
- `frontend/` - React app with Chart.js visualizations (1200+ lines)
- `model/` - Data/model pipeline:
  - `model/api.py` - FastAPI REST service (294 lines)
  - `model/database.py` - SQLAlchemy models (197 lines)
  - `model/crud.py` - Database operations (283 lines)
  - `model/knoweldge_system/` - Inference artifacts and forecast runner
    - `run_forecast.py` - LSTM forecast engine (248 lines)
    - `predict_extreme.py` - Event detection (462 lines)
    - `helpers.py` - ML utilities (274 lines)
    - `artifacts/` - Trained models for 3 cities
  - `model/retrieve_data/` - Data fetcher that appends new observations
  - `model/building_model/` - Training notebooks and datasets

**New Components:**
- `docker-compose.yml` - Orchestrates PostgreSQL, API, Frontend
- `database/init.sql` - PostgreSQL schema (6 tables, views, functions)
- `test_deployment.py` - Automated deployment tests (287 lines)

## Setup

### Option 1: Docker (Recommended)

```bash
# Install Docker Desktop from https://www.docker.com/products/docker-desktop

# Start services
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f
```

### Option 2: Local Development

1) Create and activate the virtual environment (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Install requirements:

```powershell
pip install -r requirements.txt
```

3) **[NEW]** Set up PostgreSQL (optional):

```powershell
# Using Docker PostgreSQL only
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=changeme123 postgres:16-alpine

# Initialize database
python -c "from model.database import init_db; init_db()"

# Or run init.sql manually
```

4) **[NEW]** Install Node.js for frontend:

Download from https://nodejs.org/ (version 16+)

```powershell
cd frontend
npm install
npm start  # Starts on port 3000
```

## Run: FastAPI Service

**[NEW]** Start the API server with database integration:

```powershell
# Set database URL (optional, defaults to localhost)
$env:DATABASE_URL="postgresql://weather_user:changeme123@localhost:5432/weather_forecast"

# Start API
uvicorn model.api:app --reload
```

Access:
- Interactive docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- Cities list: http://localhost:8000/cities
- Statistics: http://localhost:8000/stats

**API Endpoints:**
```bash
# Generate forecast (saves to database)
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d '{"city_name": "casablanca", "include_events": true}'

# List cities with database stats
curl http://localhost:8000/cities

# View system statistics
curl http://localhost:8000/stats
```

## Run: Knowledge System Forecast

Runs the LSTM forecast using the artifacts for a specific location.

```powershell
python .\model\knoweldge_system\run_forecast.py --artifact-path .\model\knoweldge_system\artifacts\casablanca
```

Available artifact folders include:

- `.\\model\\knoweldge_system\\artifacts\\casablanca` (2,192 training days)
- `.\\model\\knoweldge_system\\artifacts\\benimellal` (2,192 training days)
- `.\\model\\knoweldge_system\\artifacts\\sale` (2,192 training days)

## Run: Retrieve Data (Append New Observations)

Fetches yesterday's weather via Meteostat and appends the new row to the
location dataset under `model/knoweldge_system/artifacts/<location>/weather.csv`.

```powershell
python .\model\retrieve_data\fetch_historical.py --location casablanca
```

Valid locations are defined in `model/retrieve_data/locations.json`.

## 📚 Documentation

| Document | Description | Pages |
|----------|-------------|-------|
| [QUICKSTART.md](QUICKSTART.md) | 5-minute setup guide | 1 |
| [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) | Complete Docker deployment | 15 |
| [DATABASE_INTEGRATION.md](DATABASE_INTEGRATION.md) | PostgreSQL guide | 12 |
| [DEEP_ANALYSIS_REPORT.md](DEEP_ANALYSIS_REPORT.md) | Project assessment | 70 |
| [frontend/README.md](frontend/README.md) | React app documentation | 5 |

## 🧪 Testing

```bash
# Run automated deployment tests
python test_deployment.py

# Tests:
# ✓ Docker services running
# ✓ PostgreSQL connection
# ✓ API endpoints (/health, /cities, /forecast, /stats)
# ✓ Frontend accessibility
```

## 📊 Model Performance

- **Architecture:** 2-layer LSTM, 64 hidden units, 58,993 parameters
- **Temperature MAE:** 1.48°C
- **Training Data:** 6 years (2,192 days per city)
- **Lookback:** 14 days
- **Horizon:** 7 days
- **Features:** 14 variables
- **Targets:** 5 variables (temp_max, temp_min, temp_avg, precipitation, wind_speed)

## 🗄️ Database Schema

**Tables:** cities, forecasts, weather_events, users, api_logs, user_sessions

**Example Query:**
```sql
-- Latest forecast for Casablanca
SELECT f.forecast_date, f.forecast_data, f.events_data
FROM forecasts f
JOIN cities c ON f.city_id = c.id
WHERE c.name = 'casablanca'
ORDER BY f.generated_at DESC
LIMIT 1;
```

See [DATABASE_INTEGRATION.md](DATABASE_INTEGRATION.md) for complete guide.

## 🛠️ Troubleshooting

### Docker Issues
```bash
# View logs
docker-compose logs -f

# Restart services
docker-compose restart

# Rebuild
docker-compose down
docker-compose up -d --build
```

### Database Connection
```bash
# Test connection
docker exec weather_postgres pg_isready -U weather_user

# Connect to database
docker exec -it weather_postgres psql -U weather_user -d weather_forecast
```

### Port Conflicts
Edit `docker-compose.yml` to change ports 80, 8000, 5432 if already in use.

## 📦 Technology Stack

- **Backend:** Python 3.13, FastAPI 2.0, PyTorch 2.9, SQLAlchemy 2.0
- **Frontend:** React 18.3, Chart.js 4.4, Axios 1.7
- **Database:** PostgreSQL 16, psycopg2-binary 2.9
- **Infrastructure:** Docker Compose, Nginx, Uvicorn
- **ML:** PyTorch LSTM, scikit-learn, pandas, numpy

## 🎯 Project Status

**Version:** 1.0.0 (January 4, 2026)  
**Completion:** 75%

- ✅ ML Core (95/100)
- ✅ Event Detection (98/100)
- ✅ API (92/100)
- ✅ Frontend (85/100)
- ✅ Docker (85/100)
- ✅ Database (75/100)
- ⏳ Backend Services (15/100)
- ⏳ Authentication (10/100)
- ⏳ Testing (5/100)

See [DEEP_ANALYSIS_REPORT.md](DEEP_ANALYSIS_REPORT.md) for detailed assessment.

## 🆘 Support

1. Check documentation files above
2. Review API docs: http://localhost:8000/docs
3. Run test suite: `python test_deployment.py`
4. Check logs: `docker-compose logs -f`

---

**Last Updated:** January 4, 2026
