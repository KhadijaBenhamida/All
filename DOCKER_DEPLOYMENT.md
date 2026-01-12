# 🐳 Docker Deployment Guide

Complete guide for deploying the Weather Forecasting System using Docker.

## 📋 Prerequisites

- **Docker Desktop 4.0+** (Windows/Mac) or **Docker Engine 20.10+** (Linux)
- **Docker Compose 2.0+**
- **8GB RAM minimum** (16GB recommended)
- **10GB free disk space**

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd C:\Users\Khadi\projet_kulxi

# Copy environment template
copy .env.example .env

# Edit .env file and set your passwords
# IMPORTANT: Change POSTGRES_PASSWORD, SECRET_KEY, JWT_SECRET_KEY
```

### 2. Build and Run

```bash
# Build all services
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

### 3. Verify Deployment

```bash
# Check service status
docker-compose ps

# Test API
curl http://localhost:8000/health

# Access frontend
# Open browser: http://localhost
```

## 📦 Service Overview

| Service | Port | URL | Description |
|---------|------|-----|-------------|
| **Frontend** | 80 | http://localhost | React app with Nginx |
| **Model API** | 8000 | http://localhost:8000 | FastAPI LSTM service |
| **PostgreSQL** | 5432 | localhost:5432 | Database |

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Database
POSTGRES_PASSWORD=your_secure_password_here
POSTGRES_USER=weather_user
POSTGRES_DB=weather_forecast

# API Security
SECRET_KEY=generate_with_openssl_rand_hex_32
JWT_SECRET_KEY=generate_with_openssl_rand_hex_32

# Monitoring
LOG_LEVEL=INFO
```

### Generate Secure Keys

```bash
# PowerShell
-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})

# Or use Python
python -c "import secrets; print(secrets.token_hex(32))"
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                   Internet                       │
└────────────────────┬────────────────────────────┘
                     │ Port 80
                     ▼
┌─────────────────────────────────────────────────┐
│         Frontend Container (Nginx)               │
│   - React SPA                                    │
│   - Static files                                 │
│   - Reverse proxy to API                         │
└────────────────────┬────────────────────────────┘
                     │ Internal network
                     ▼
┌─────────────────────────────────────────────────┐
│         Model API Container (FastAPI)            │
│   - LSTM inference                               │
│   - Event detection                              │
│   - REST endpoints                               │
└────────────────────┬────────────────────────────┘
                     │ Port 5432
                     ▼
┌─────────────────────────────────────────────────┐
│        PostgreSQL Container                      │
│   - Forecast history                             │
│   - User data                                    │
│   - Event logs                                   │
└─────────────────────────────────────────────────┘
```

## 📊 Database Initialization

The database schema is automatically initialized on first startup from `database/init.sql`.

### Tables Created:
- `users` - User accounts
- `cities` - Location metadata
- `forecasts` - Historical predictions
- `weather_events` - Extreme event logs
- `api_logs` - Request tracking
- `user_sessions` - Auth sessions

### Connect to Database:

```bash
# Using Docker exec
docker exec -it weather_postgres psql -U weather_user -d weather_forecast

# Or use external client
Host: localhost
Port: 5432
Database: weather_forecast
User: weather_user
Password: (from .env)
```

## 🔍 Monitoring & Logs

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f model-api
docker-compose logs -f frontend
docker-compose logs -f postgres

# Last 100 lines
docker-compose logs --tail=100 model-api
```

### Check Health

```bash
# Service health status
docker-compose ps

# API health check
curl http://localhost:8000/health

# Database health
docker exec weather_postgres pg_isready -U weather_user
```

### Container Stats

```bash
# Real-time resource usage
docker stats

# Detailed container info
docker inspect weather_model_api
```

## 🛠️ Maintenance

### Stop Services

```bash
# Stop all services
docker-compose stop

# Stop specific service
docker-compose stop frontend

# Stop and remove containers
docker-compose down
```

### Update Services

```bash
# Rebuild after code changes
docker-compose build model-api

# Restart specific service
docker-compose restart model-api

# Full rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Backup Database

```bash
# Create backup
docker exec weather_postgres pg_dump -U weather_user weather_forecast > backup.sql

# Restore backup
docker exec -i weather_postgres psql -U weather_user weather_forecast < backup.sql
```

### Clean Up

```bash
# Remove stopped containers
docker-compose rm

# Remove volumes (⚠️ DELETES DATA)
docker-compose down -v

# Remove images
docker rmi $(docker images -f "dangling=true" -q)

# Full cleanup (⚠️ NUCLEAR OPTION)
docker system prune -a --volumes
```

## 🐛 Troubleshooting

### Frontend Not Loading

```bash
# Check nginx logs
docker-compose logs frontend

# Rebuild frontend
docker-compose build --no-cache frontend
docker-compose up -d frontend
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

### Database Connection Issues

```bash
# Check postgres is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Test connection
docker exec weather_postgres pg_isready -U weather_user

# Recreate database (⚠️ DELETES DATA)
docker-compose down postgres
docker volume rm projet_kulxi_postgres_data
docker-compose up -d postgres
```

### Port Conflicts

If ports 80, 8000, or 5432 are already in use:

```bash
# Change ports in docker-compose.yml
ports:
  - "8080:80"  # Frontend on 8080
  - "8001:8000"  # API on 8001
  - "5433:5432"  # Postgres on 5433
```

### Out of Memory

```bash
# Increase Docker memory limit in Docker Desktop settings
# Minimum: 8GB, Recommended: 16GB

# Or reduce workers in .env
API_WORKERS=2
```

## 🔐 Security Best Practices

1. **Change Default Passwords:**
   ```bash
   # Generate strong passwords
   POSTGRES_PASSWORD=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
   ```

2. **Use Secrets Management:**
   ```bash
   # Don't commit .env file
   echo ".env" >> .gitignore
   ```

3. **Enable HTTPS in Production:**
   - Use Let's Encrypt with Nginx
   - Add SSL certificates
   - Redirect HTTP to HTTPS

4. **Firewall Rules:**
   ```bash
   # Only expose port 80/443
   # Block direct access to 8000, 5432
   ```

5. **Regular Updates:**
   ```bash
   # Update base images
   docker-compose pull
   docker-compose build --pull
   ```

## 📈 Performance Tuning

### API Workers

```yaml
# In docker-compose.yml
environment:
  - API_WORKERS=4  # 2 * CPU cores
```

### Database Connections

```yaml
# In docker-compose.yml for postgres
command: 
  - postgres
  - -c
  - max_connections=100
  - -c
  - shared_buffers=256MB
```

### Nginx Caching

```nginx
# In frontend/nginx.conf
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m max_size=100m;

location /api/ {
    proxy_cache api_cache;
    proxy_cache_valid 200 5m;
}
```

## 🚀 Production Deployment

### AWS EC2

```bash
# Install Docker
sudo yum update -y
sudo yum install docker -y
sudo service docker start
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Deploy
git clone <your-repo>
cd projet_kulxi
cp .env.example .env
# Edit .env with production values
docker-compose up -d
```

### DigitalOcean Droplet

```bash
# Use Docker Droplet image
# Or install manually
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Deploy as above
```

### Azure Container Instances

```bash
# Build and push to Azure Container Registry
az acr build --registry <registry-name> --image weather-api:latest .

# Deploy with Azure Container Instances
az container create --resource-group <rg> --name weather-forecast --image <registry>.azurecr.io/weather-api:latest
```

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Reference](https://docs.docker.com/compose/compose-file/)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [PostgreSQL Docker](https://hub.docker.com/_/postgres)

## 🆘 Support

If you encounter issues:

1. Check logs: `docker-compose logs -f`
2. Verify `.env` configuration
3. Ensure Docker has enough resources (8GB+ RAM)
4. Check firewall/antivirus blocking ports
5. Review the analysis report: `DEEP_ANALYSIS_REPORT.md`

---

**Created:** January 4, 2026  
**Last Updated:** January 4, 2026  
**Version:** 1.0.0
