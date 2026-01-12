# 🚀 Quick Start Guide

Complete setup guide to get the Weather Forecasting System running in 5 minutes.

## ⚡ Quick Start (Docker - Recommended)

### 1. Prerequisites

Install:
- [Docker Desktop](https://www.docker.com/products/docker-desktop) (Windows/Mac) or Docker Engine (Linux)
- Minimum 8GB RAM, 10GB disk space

### 2. Setup

```bash
# Navigate to project
cd C:\Users\Khadi\projet_kulxi

# Copy environment file
copy .env.example .env

# IMPORTANT: Edit .env and set secure passwords
# Change: POSTGRES_PASSWORD, SECRET_KEY, JWT_SECRET_KEY
notepad .env
```

### 3. Start Services

```bash
# Build and start all services
docker-compose up -d

# Wait 30 seconds for initialization
timeout /t 30

# Check status
docker-compose ps
```

### 4. Test Deployment

```bash
# Run test script
python test_deployment.py

# Or test manually:
# 1. API health: http://localhost:8000/health
# 2. API docs: http://localhost:8000/docs
# 3. Frontend: http://localhost
```

### 5. Use the App

**Web Interface:**
1. Open browser: http://localhost
2. Select city (Casablanca, Beni Mellal, or Salé)
3. View 7-day forecast with charts
4. Check extreme event alerts

**API Directly:**
```bash
# Generate forecast
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d "{\"city_name\": \"casablanca\"}"

# List cities
curl http://localhost:8000/cities

# View statistics
curl http://localhost:8000/stats
```

## 🛠️ Local Development (Without Docker)

### 1. Install Node.js

Download from: https://nodejs.org/en/download/
- Choose Windows installer (.msi)
- Version 16+ required
- Verify: `node --version` and `npm --version`

### 2. Install PostgreSQL (Optional)

Download from: https://www.postgresql.org/download/
- Create database: `weather_forecast`
- Create user: `weather_user`
- Set connection in .env

Or use Docker PostgreSQL only:
```bash
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=changeme123 postgres:16-alpine
```

### 3. Setup Python Backend

```bash
cd C:\Users\Khadi\projet_kulxi

# Activate virtual environment
.venv\Scripts\activate

# Install dependencies (already done)
pip install -r requirements.txt

# Initialize database (if using PostgreSQL)
python -c "from model.database import init_db; init_db()"

# Start API
uvicorn model.api:app --reload
```

### 4. Setup React Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### 5. Test

- API: http://localhost:8000/docs
- Frontend: http://localhost:3000
- Generate forecast and check database

## 📊 Verify Installation

### Check Services

```bash
# Check Docker services
docker-compose ps

# Check API logs
docker-compose logs -f model-api

# Check database logs
docker-compose logs postgres

# Check frontend logs
docker-compose logs frontend
```

### Test API Endpoints

```bash
# Health check
curl http://localhost:8000/health

# List cities
curl http://localhost:8000/cities

# Generate forecast
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d "{\"city_name\": \"casablanca\", \"include_events\": true}"

# View stats
curl http://localhost:8000/stats
```

### Check Database

```bash
# Connect to PostgreSQL
docker exec -it weather_postgres psql -U weather_user -d weather_forecast

# Run queries
SELECT COUNT(*) FROM cities;
SELECT COUNT(*) FROM forecasts;
SELECT COUNT(*) FROM weather_events;

# Exit
\q
```

## 🐛 Troubleshooting

### Port Conflicts

If ports 80, 8000, or 5432 are already in use:

```yaml
# Edit docker-compose.yml
services:
  frontend:
    ports:
      - "8080:80"  # Change from 80
  model-api:
    ports:
      - "8001:8000"  # Change from 8000
  postgres:
    ports:
      - "5433:5432"  # Change from 5432
```

### Services Not Starting

```bash
# Check Docker Desktop is running
# View logs for errors
docker-compose logs

# Restart services
docker-compose restart

# Full rebuild
docker-compose down
docker-compose up -d --build
```

### Database Connection Errors

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Test connection
docker exec weather_postgres pg_isready -U weather_user

# Recreate database
docker-compose down postgres
docker volume rm projet_kulxi_postgres_data
docker-compose up -d postgres
```

### Frontend Not Loading

```bash
# Check nginx logs
docker-compose logs frontend

# Rebuild frontend
docker-compose build --no-cache frontend
docker-compose up -d frontend

# Or use local development
cd frontend
npm start
```

### API Errors

```bash
# Check API logs
docker-compose logs model-api

# Verify model artifacts exist
docker exec weather_model_api ls -la /app/model/knoweldge_system/artifacts/

# Restart API
docker-compose restart model-api
```

## 📁 Project Structure

```
projet_kulxi/
├── model/                      # Backend (Python/FastAPI)
│   ├── api.py                 # FastAPI application
│   ├── database.py            # SQLAlchemy models
│   ├── crud.py                # Database operations
│   ├── Dockerfile             # Docker image
│   └── knoweldge_system/      # ML models
│       ├── artifacts/         # Trained models
│       ├── run_forecast.py    # Forecast engine
│       ├── predict_extreme.py # Event detection
│       └── helpers.py         # ML utilities
├── frontend/                   # Frontend (React)
│   ├── src/
│   │   ├── App.js            # Main component
│   │   ├── components/       # UI components
│   │   └── services/         # API client
│   ├── Dockerfile            # Docker image
│   └── nginx.conf            # Nginx config
├── database/
│   └── init.sql              # PostgreSQL schema
├── docker-compose.yml         # Orchestration
├── .env.example              # Environment template
├── test_deployment.py        # Test script
└── requirements.txt          # Python dependencies
```

## 🎯 Next Steps

1. **Production Deployment:**
   - Follow [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)
   - Set up HTTPS with Let's Encrypt
   - Configure firewall rules
   - Set up monitoring

2. **Database Management:**
   - Read [DATABASE_INTEGRATION.md](DATABASE_INTEGRATION.md)
   - Set up backups
   - Configure retention policies

3. **Development:**
   - Read [DEEP_ANALYSIS_REPORT.md](DEEP_ANALYSIS_REPORT.md)
   - Check backend/ for service layer
   - Implement authentication

4. **Monitoring:**
   - View API stats: http://localhost:8000/stats
   - Check database views: forecast_stats, event_summary
   - Set up alerting for extreme events

## 📚 Documentation

- [DEEP_ANALYSIS_REPORT.md](DEEP_ANALYSIS_REPORT.md) - Project assessment
- [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) - Deployment guide
- [DATABASE_INTEGRATION.md](DATABASE_INTEGRATION.md) - Database guide
- [frontend/README.md](frontend/README.md) - Frontend docs
- API Docs: http://localhost:8000/docs

## 🆘 Support

If issues persist:
1. Check all documentation files
2. Review logs: `docker-compose logs -f`
3. Verify .env configuration
4. Ensure Docker has enough resources (8GB+ RAM)
5. Run test script: `python test_deployment.py`

---

**Version:** 1.0.0  
**Last Updated:** January 4, 2026  
**Estimated Setup Time:** 5-10 minutes
