# 📊 Database Integration Guide

PostgreSQL database integration for the Weather Forecasting System.

## 📦 Components

### 1. Database Models ([database.py](model/database.py))

SQLAlchemy ORM models representing the database schema:

**Tables:**
- **users** - User accounts with authentication
- **cities** - Location metadata and model status
- **forecasts** - Historical weather predictions
- **weather_events** - Extreme event logs
- **api_logs** - Request tracking and analytics
- **user_sessions** - Authentication sessions

**Key Features:**
- UUID primary keys for security
- Foreign key relationships with cascading deletes
- Automatic timestamps (created_at, updated_at)
- JSONB columns for flexible forecast data
- PostgreSQL-specific types (UUID, INET, JSONB)

### 2. CRUD Operations ([crud.py](model/crud.py))

Service layer providing database operations:

**City Operations:**
- `get_city(db, city_id)` - Get city by ID
- `get_city_by_name(db, name)` - Get city by name
- `get_cities(db)` - List all cities
- `create_city(db, name, ...)` - Create new city

**Forecast Operations:**
- `create_forecast(db, city_id, forecast_date, ...)` - Save forecast
- `get_latest_forecast(db, city_id)` - Get most recent
- `get_forecasts_by_city(db, city_id)` - List city forecasts
- `get_forecasts_by_date_range(db, city_id, start, end)` - Date range query
- `delete_old_forecasts(db, days=30)` - Cleanup

**Event Operations:**
- `create_weather_event(db, forecast_id, ...)` - Save event
- `get_events_by_forecast(db, forecast_id)` - Get forecast events
- `get_events_by_severity(db, city_id, severity)` - Filter by severity
- `get_upcoming_events(db, city_id, days_ahead=7)` - Future events

**Statistics:**
- `get_forecast_stats(db, city_id)` - Forecast counts
- `get_event_stats(db, city_id)` - Event counts by severity
- `get_api_stats(db, hours=24)` - API usage metrics

### 3. API Integration ([api.py](model/api.py))

FastAPI endpoints now persist data to PostgreSQL:

**Modified Endpoints:**
- `GET /health` - Includes database connection status
- `POST /forecast` - Saves forecast + events to database
- `GET /cities` - Shows database statistics per city
- `GET /stats` - System-wide statistics (NEW)

**Dependency Injection:**
```python
@app.post("/forecast")
def forecast(req: ForecastRequest, db: Session = Depends(get_db)):
    # Automatic DB session management
    # Committed on success, rolled back on error
```

## 🚀 Usage

### Start with Docker

```bash
# Start all services (PostgreSQL + API + Frontend)
docker-compose up -d

# Check logs
docker-compose logs -f model-api

# Access API
curl http://localhost:8000/health
```

### Local Development (Without Docker)

```bash
# Install dependencies
pip install sqlalchemy==2.0.36 alembic==1.15.0 psycopg2-binary==2.9.11

# Set database URL
export DATABASE_URL="postgresql://weather_user:password@localhost:5432/weather_forecast"

# Start PostgreSQL (if not using Docker)
# Option 1: Docker PostgreSQL only
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=changeme123 postgres:16-alpine

# Option 2: Local PostgreSQL
# Ensure PostgreSQL is running and create database

# Initialize database
cd c:\Users\Khadi\projet_kulxi
python -c "from model.database import init_db; init_db()"

# Start API
uvicorn model.api:app --reload
```

### Generate Forecast with Database Persistence

```bash
# POST request
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d '{"city_name": "casablanca"}'

# Forecast is automatically saved to database
# Check forecasts table for record
# Check weather_events table for detected events
```

### Query Database Directly

```bash
# Connect to PostgreSQL
docker exec -it weather_postgres psql -U weather_user -d weather_forecast

# View forecasts
SELECT id, city_id, forecast_date, generated_at FROM forecasts ORDER BY generated_at DESC LIMIT 5;

# View events by severity
SELECT city_id, event_type, severity, start_date, description FROM weather_events WHERE severity = 'EXTREME';

# View forecast stats
SELECT * FROM forecast_stats;

# View event summary
SELECT * FROM event_summary;
```

## 📊 Database Schema

### Forecasts Table

```sql
CREATE TABLE forecasts (
    id UUID PRIMARY KEY,
    city_id INTEGER REFERENCES cities(id),
    forecast_date DATE NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    model_version VARCHAR(50) DEFAULT 'WeatherLSTM-v1',
    horizon_days INTEGER DEFAULT 7,
    forecast_data JSONB NOT NULL,  -- Daily predictions
    events_data JSONB,              -- Event summary
    metadata JSONB                  -- Model metadata
);
```

**Example forecast_data:**
```json
{
  "forecast": [
    {
      "day": 1,
      "date": "2026-01-05",
      "temperature_max": 18.5,
      "temperature_min": 12.3,
      "precipitation": 2.4,
      "wind_speed": 8.2,
      "visibility": 9.5
    }
  ]
}
```

### Weather Events Table

```sql
CREATE TABLE weather_events (
    id UUID PRIMARY KEY,
    forecast_id UUID REFERENCES forecasts(id),
    city_id INTEGER REFERENCES cities(id),
    event_type VARCHAR(50) NOT NULL,        -- heat_wave, cold_spell, etc.
    severity VARCHAR(20) NOT NULL,          -- EXTREME, HIGH, MODERATE, LOW
    confidence VARCHAR(20),                 -- high, medium, low
    start_date DATE NOT NULL,
    end_date DATE,
    duration_days INTEGER,
    description TEXT,
    recommendations TEXT[],                 -- Safety advisories
    event_data JSONB,                       -- Detailed metrics
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## 🔍 Querying Examples

### Python with CRUD Functions

```python
from model.database import SessionLocal
from model import crud

# Create session
db = SessionLocal()

# Get city
city = crud.get_city_by_name(db, "casablanca")

# Get latest forecast
forecast = crud.get_latest_forecast(db, city.id)
print(f"Forecast: {forecast.forecast_data}")

# Get upcoming extreme events
events = crud.get_events_by_severity(db, city.id, "EXTREME")
for event in events:
    print(f"{event.event_type}: {event.description}")

# Get statistics
stats = crud.get_forecast_stats(db, city.id)
print(f"Total forecasts: {stats['total_forecasts']}")

db.close()
```

### Direct SQL Queries

```sql
-- Most recent forecasts per city
SELECT c.name, f.forecast_date, f.generated_at, 
       (f.forecast_data->'forecast'->0->>'temperature_max')::FLOAT AS temp_max
FROM forecasts f
JOIN cities c ON f.city_id = c.id
ORDER BY c.name, f.generated_at DESC;

-- Events in next 7 days
SELECT c.name, we.event_type, we.severity, we.start_date, we.description
FROM weather_events we
JOIN cities c ON we.city_id = c.id
WHERE we.start_date BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL '7 days'
ORDER BY we.severity DESC, we.start_date;

-- City with most extreme events
SELECT c.name, COUNT(*) AS extreme_count
FROM weather_events we
JOIN cities c ON we.city_id = c.id
WHERE we.severity = 'EXTREME'
GROUP BY c.name
ORDER BY extreme_count DESC;

-- Average temperature trend
SELECT f.forecast_date,
       AVG((f.forecast_data->'forecast'->0->>'temperature_max')::FLOAT) AS avg_max_temp
FROM forecasts f
WHERE f.generated_at > NOW() - INTERVAL '30 days'
GROUP BY f.forecast_date
ORDER BY f.forecast_date;
```

## 🛠️ Maintenance

### Cleanup Old Data

```python
from model.database import SessionLocal
from model import crud

db = SessionLocal()

# Delete forecasts older than 30 days
deleted_count = crud.delete_old_forecasts(db, days=30)
print(f"Deleted {deleted_count} old forecasts")

# Delete logs older than 90 days
log_count = crud.delete_old_logs(db, days=90)
print(f"Deleted {log_count} old logs")

db.close()
```

### Backup Database

```bash
# Full backup
docker exec weather_postgres pg_dump -U weather_user weather_forecast > backup_$(date +%Y%m%d).sql

# Schema only
docker exec weather_postgres pg_dump -U weather_user -s weather_forecast > schema.sql

# Data only
docker exec weather_postgres pg_dump -U weather_user -a weather_forecast > data.sql
```

### Restore Database

```bash
# Restore from backup
docker exec -i weather_postgres psql -U weather_user weather_forecast < backup_20260104.sql
```

## 🔐 Security Best Practices

1. **Environment Variables:**
   ```bash
   # Never commit passwords
   export DATABASE_URL="postgresql://user:password@host:port/dbname"
   ```

2. **Least Privilege:**
   ```sql
   -- Create read-only user
   CREATE USER weather_readonly WITH PASSWORD 'secure_password';
   GRANT CONNECT ON DATABASE weather_forecast TO weather_readonly;
   GRANT SELECT ON ALL TABLES IN SCHEMA public TO weather_readonly;
   ```

3. **Connection Pooling:**
   ```python
   # Already configured in database.py
   engine = create_engine(
       DATABASE_URL,
       pool_size=10,        # Max 10 connections
       max_overflow=20,     # Allow 20 overflow
       pool_pre_ping=True   # Verify connections
   )
   ```

## 📈 Performance Tips

1. **Indexes** - Already created on frequently queried columns:
   - `forecasts(city_id, forecast_date)`
   - `weather_events(city_id, start_date, severity)`
   - `api_logs(created_at, user_id)`

2. **JSONB Indexes** - For fast JSON queries:
   ```sql
   CREATE INDEX idx_forecast_data_gin ON forecasts USING GIN (forecast_data);
   ```

3. **Pagination** - Always use skip/limit:
   ```python
   forecasts = crud.get_forecasts_by_city(db, city_id, skip=0, limit=50)
   ```

4. **Connection Management** - Use dependency injection:
   ```python
   @app.get("/endpoint")
   def endpoint(db: Session = Depends(get_db)):
       # DB session auto-closed
       pass
   ```

## 🆘 Troubleshooting

### Connection Errors

```python
# Check connection
from model.database import check_db_connection
if check_db_connection():
    print("✓ Connected")
else:
    print("✗ Connection failed")
```

### Database Not Initialized

```python
# Reinitialize
from model.database import init_db
init_db()
```

### Missing Tables

```bash
# Recreate from init.sql
docker exec -i weather_postgres psql -U weather_user weather_forecast < database/init.sql
```

### View Logs

```bash
# API logs
docker-compose logs model-api | grep -i "database"

# PostgreSQL logs
docker-compose logs postgres
```

## 🔄 Migration (Future)

When schema changes are needed:

```bash
# Generate migration
alembic revision --autogenerate -m "Add column to forecasts"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

---

**Database Version:** PostgreSQL 16  
**ORM:** SQLAlchemy 2.0.36  
**Migration Tool:** Alembic 1.15.0  
**Created:** January 4, 2026
