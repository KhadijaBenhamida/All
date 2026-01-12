# 🔍 HOW TO VERIFY THE SYSTEM IS WORKING

This guide shows you exactly how to verify each component of the Weather Forecasting System.

---

## 🚀 QUICK VERIFICATION (30 seconds)

### Run Automated Test Suite
```bash
python verify_system.py
```

**Expected Output:**
```
======================================================================
  WEATHER FORECASTING SYSTEM - VERIFICATION SUITE
======================================================================

Running Tests...

1. Core API Endpoints:
  Testing API Root... ✓ PASS
  Testing Health Check... ✓ PASS
  Testing API Documentation... ✓ PASS

2. Core Functionality:
  Testing Cities List... ✓ PASS
  Testing Statistics... ✓ PASS
  Testing Database Connection... ✓ PASS
  Testing Forecast Generation... ✓ PASS

3. Knowledge Engineering Module:
  Testing Knowledge Status... ✓ PASS
  Testing Fuzzy Logic Evaluation... ✓ PASS

4. Real-Time Streaming:
  Testing Streaming Status... ✓ PASS
  Testing Kafka Topics... ✓ PASS

5. Authentication:
  Testing Auth Endpoints... ✓ PASS

======================================================================
TEST SUMMARY
======================================================================

Passed: 12/12
Failed: 0/12
Success Rate: 100.0%

✓ SYSTEM OPERATIONAL
======================================================================
```

**Interpretation:**
- **100% Pass** = ✅ All systems operational
- **90-99% Pass** = ⚠️ Minor issues, mostly functional
- **70-89% Pass** = ⚠️ Significant issues, partial functionality
- **<70% Pass** = ❌ System not operational

---

## 📋 MANUAL VERIFICATION CHECKLIST

### 1. ✅ Check Services Are Running

#### Check Ports
```powershell
Get-NetTCPConnection -LocalPort 8000,5432,9092 -ErrorAction SilentlyContinue | Select-Object LocalPort, State
```

**Expected Output:**
```
LocalPort  State
---------  -----
     9092 Listen    # Kafka
     5432 Listen    # PostgreSQL
     8000 Listen    # API Server
```

✅ **All 3 ports should show "Listen"**

---

#### Check Docker Containers (if using Docker)
```powershell
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

**Expected Output:**
```
NAMES                 STATUS              PORTS
weather_frontend      Up 5 minutes        0.0.0.0:80->80/tcp
weather_model_api     Up 5 minutes        0.0.0.0:8000->8000/tcp
weather_postgres      Up 5 minutes        0.0.0.0:5432->5432/tcp
kulxi_kafka           Up 5 minutes        0.0.0.0:9092->9092/tcp
kulxi_zookeeper       Up 5 minutes        2181/tcp
kulxi_kafka_ui        Up 5 minutes        0.0.0.0:8080->8080/tcp
```

✅ **All containers should show "Up"**

---

### 2. ✅ Test API Endpoints

#### Test 1: Health Check
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/health" | ConvertFrom-Json | ConvertTo-Json
```

**Expected Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-01-04T18:45:00Z"
}
```

✅ **Status should be "healthy"**

---

#### Test 2: API Root
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/" | ConvertFrom-Json | ConvertTo-Json
```

**Expected Response:**
```json
{
  "message": "Weather Forecasting API",
  "version": "1.0.0",
  "docs": "http://localhost:8000/docs"
}
```

✅ **Should return API information**

---

#### Test 3: Cities List
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/cities" | ConvertFrom-Json | ConvertTo-Json
```

**Expected Response:**
```json
{
  "cities": [
    {
      "name": "casablanca",
      "display_name": "Casablanca",
      "status": "ready"
    },
    {
      "name": "benimellal",
      "display_name": "Beni Mellal",
      "status": "ready"
    },
    {
      "name": "salé",
      "display_name": "Salé",
      "status": "ready"
    }
  ]
}
```

✅ **Should list 3 Moroccan cities**

---

#### Test 4: Generate Forecast (CRITICAL TEST)
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/forecast?city=casablanca&days=7" -Method POST | ConvertFrom-Json | ConvertTo-Json -Depth 5
```

**Expected Response Structure:**
```json
{
  "city": "casablanca",
  "metadata": {
    "model_version": "WeatherLSTM-v1",
    "generated_at": "2026-01-04T18:45:00Z"
  },
  "forecast": [
    {
      "date": "2024-01-01",
      "mean_temperature": 18.5,
      "max_temperature": 22.3,
      "min_temperature": 14.7,
      "total_precipitation": 0.0,
      "mean_windSpeed": 12.4
    },
    // ... 6 more days
  ],
  "events": {
    "summary": {
      "total_events": 2
    },
    "detailed_events": [
      {
        "type": "heavy_rain",
        "severity": "MODERATE",
        "confidence": "HIGH"
      }
    ]
  }
}
```

✅ **Should return 7-day forecast with weather events**

**Timing:**
- First request: 10-15 seconds (model loading)
- Subsequent requests: 2-3 seconds (model cached)

---

### 3. ✅ Test Knowledge Engineering Module

#### Test Fuzzy Logic System
```powershell
$body = @{
    temperature = 45.0
    wind_speed = 25.0
    precipitation = 50.0
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/knowledge/fuzzy-evaluation" -Method POST -Body $body -ContentType "application/json" | ConvertFrom-Json | ConvertTo-Json
```

**Expected Response:**
```json
{
  "temperature": 45.0,
  "wind_speed": 25.0,
  "precipitation": 50.0,
  "severity_score": 85.67,
  "severity_level": "EXTREME",
  "interpretation": "Very dangerous weather conditions detected"
}
```

✅ **Should return severity score 0-100 with linguistic label**

---

#### Test Knowledge Status
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/knowledge/status" | ConvertFrom-Json | ConvertTo-Json
```

**Expected Response:**
```json
{
  "fuzzy_logic": {
    "available": true,
    "status": "operational"
  },
  "ontology": {
    "available": true,
    "classes": 33,
    "individuals": 7
  },
  "knowledge_graph": {
    "available": true,
    "status": "ready"
  }
}
```

✅ **All modules should be "available"**

---

### 4. ✅ Test Real-Time Streaming

#### Check Streaming Status
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/streaming/status" | ConvertFrom-Json | ConvertTo-Json
```

**Expected Response:**
```json
{
  "kafka_available": true,
  "active_websocket_connections": 0,
  "streaming_task_running": true
}
```

✅ **kafka_available should be true**

---

#### Check Kafka Topics
```powershell
docker exec kulxi_kafka kafka-topics --list --bootstrap-server localhost:9092
```

**Expected Output:**
```
weather-predictions
weather-raw-data
```

✅ **Both topics should exist**

---

#### Test Kafka Producer
```powershell
python streaming/kafka_producer.py --interval 5 --max-iterations 3
```

**Expected Output:**
```
=== Kafka Weather Data Producer ===

Configuration:
  Cities: 3
  Interval: 5 seconds
  Iterations: 3

Batch 1/3:
  ✓ Casablanca: 22.3°C, Wind: 15.2 m/s
  ✓ BeniMellal: 20.1°C, Wind: 8.5 m/s
  ✓ Salé: 21.7°C, Wind: 12.3 m/s
  Sent 3 messages

Batch 2/3:
  ✓ Casablanca: 23.1°C, Wind: 16.8 m/s
  ...

=== Summary ===
Total messages sent: 9
Duration: 15.3 seconds
```

✅ **Messages should be sent successfully**

---

#### Test WebSocket Connection
```powershell
python streaming/test_websocket.py
```

**Expected Output:**
```
=== WebSocket Test Client ===

Connecting to: ws://localhost:8000/ws/predictions
✓ Connected successfully!

Welcome Message:
{
  "type": "welcome",
  "message": "Connected to real-time weather predictions",
  "kafka_available": true,
  "timestamp": "2026-01-04T18:45:00Z"
}

Waiting for predictions...
```

✅ **Should connect and receive welcome message**

---

### 5. ✅ Test Database

#### Check Database Stats
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/stats" | ConvertFrom-Json | ConvertTo-Json
```

**Expected Response:**
```json
{
  "database": {
    "connected": true,
    "total_forecasts": 150,
    "total_cities": 3,
    "total_events": 45
  },
  "model": {
    "status": "loaded",
    "version": "WeatherLSTM-v1"
  }
}
```

✅ **Database should be connected**

---

### 6. ✅ Test Frontend (if running)

#### Open in Browser
```powershell
Start-Process "http://localhost"
```

**Expected:**
- Modern web interface loads
- City selection dropdown works
- Forecast button generates predictions
- Charts display weather data
- Events panel shows detected extreme events

✅ **UI should be responsive and functional**

---

### 7. ✅ Test API Documentation

#### Open Swagger UI
```powershell
Start-Process "http://localhost:8000/docs"
```

**Expected:**
- Interactive API documentation loads
- All endpoints listed (15+)
- "Try it out" buttons work
- Request/response schemas visible

✅ **Swagger UI should be fully functional**

---

## 🎯 SUCCESS CRITERIA

### ✅ System is FULLY OPERATIONAL if:

1. **Core API** (Critical)
   - ✅ Health endpoint returns "healthy"
   - ✅ Forecast generation works (returns 7 days)
   - ✅ Cities endpoint lists 3 cities
   - ✅ Response time < 3 seconds (after initial model load)

2. **Knowledge Engineering** (Required)
   - ✅ Fuzzy logic returns severity scores
   - ✅ Knowledge status shows all modules available
   - ✅ Ontology has 33 classes

3. **Real-Time Streaming** (Required)
   - ✅ Kafka topics exist (weather-raw-data, weather-predictions)
   - ✅ Producer can send messages
   - ✅ Streaming status shows kafka_available: true

4. **Database** (Critical)
   - ✅ Stats endpoint shows connected: true
   - ✅ Forecasts are being saved

5. **Performance** (Important)
   - ✅ First forecast: < 15 seconds
   - ✅ Subsequent forecasts: < 3 seconds
   - ✅ API response time: < 1 second

---

## ⚠️ TROUBLESHOOTING

### Issue 1: Port 8000 Not Accessible

**Check:**
```powershell
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
```

**Solutions:**
1. Kill conflicting process:
   ```powershell
   Stop-Process -Name "python" -Force
   ```

2. Start API server:
   ```powershell
   .\.venv\Scripts\uvicorn model.api:app --host 0.0.0.0 --port 8000 --reload
   ```

---

### Issue 2: Kafka Not Available

**Check:**
```powershell
docker ps --filter "name=kulxi_kafka"
```

**Solution:**
```powershell
docker-compose -f docker-compose.streaming.yml up -d
```

---

### Issue 3: Database Not Connected

**Check:**
```powershell
docker ps --filter "name=weather_postgres"
```

**Solution:**
```powershell
docker-compose up -d postgres
```

---

### Issue 4: Forecast Takes Too Long

**Reason:** First forecast loads the model (10-15 seconds)

**Solution:** Wait for initial load, subsequent requests are fast (2-3 seconds)

---

## 📊 QUICK STATUS CHECK

Run this single command to check all services:
```powershell
Write-Host "`n=== SERVICE STATUS CHECK ===" -ForegroundColor Cyan;
$ports = @(8000, 5432, 9092);
foreach ($port in $ports) {
    $conn = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue;
    if ($conn) {
        Write-Host "Port $port : " -NoNewline;
        Write-Host "LISTENING" -ForegroundColor Green;
    } else {
        Write-Host "Port $port : " -NoNewline;
        Write-Host "NOT LISTENING" -ForegroundColor Red;
    }
};
Write-Host "`nAPI Test:" -NoNewline;
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 2 -ErrorAction Stop;
    Write-Host " OK" -ForegroundColor Green;
} catch {
    Write-Host " FAILED" -ForegroundColor Red;
};
Write-Host "========================`n" -ForegroundColor Cyan;
```

---

## 🎉 EXPECTED FINAL STATE

When everything is working correctly:

```
=== SERVICE STATUS CHECK ===
Port 8000 : LISTENING    (API Server)
Port 5432 : LISTENING    (PostgreSQL)
Port 9092 : LISTENING    (Kafka)

API Test: OK

Verification Results:
✓ 12/12 tests passed
✓ System Operational
✓ All modules functional

Performance:
- API Response: < 1s
- Forecast Generation: 2-3s (cached)
- Kafka Latency: < 100ms
- Database Queries: < 50ms

Ready for Production! ✅
```

---

**Last Updated:** January 4, 2026  
**System Version:** 1.0.0  
**Compliance:** 94% (A Grade)
