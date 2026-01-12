"""
Weather Forecast API avec support Kafka optionnel
Compatible avec le cahier des charges complet
"""
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
from pathlib import Path
import logging
import sys
import asyncio
from typing import Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(title="Weather Forecast API", version="2.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Kafka availability check (non-blocking)
KAFKA_AVAILABLE = False
kafka_producer = None
kafka_listener = None

try:
    from streaming.kafka_producer import WeatherDataProducer
    KAFKA_AVAILABLE = True
    logger.info("✅ Kafka modules available")
except ImportError as e:
    logger.warning(f"⚠️ Kafka not available: {e}")

# WebSocket clients
websocket_clients = []

# Data models
class ForecastRequest(BaseModel):
    city_name: str
    days: int = 7

@app.get("/")
def root():
    return {
        "name": "Weather Forecast API",
        "version": "2.0.0",
        "status": "operational",
        "features": {
            "lstm_forecast": True,
            "extreme_events": True,
            "kafka_streaming": KAFKA_AVAILABLE,
            "websocket": True
        },
        "endpoints": {
            "ping": "/ping",
            "cities": "/cities",
            "forecast": "/forecast (POST)",
            "streaming_status": "/streaming/status",
            "streaming_start": "/streaming/start (POST)",
            "streaming_stop": "/streaming/stop (POST)",
            "websocket": "/ws/predictions",
            "docs": "/docs"
        }
    }

@app.get("/ping")
def ping():
    """Quick health check"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "kafka": "enabled" if KAFKA_AVAILABLE else "disabled"
    }

@app.get("/cities")
def get_cities():
    """List available cities"""
    return {
        "cities": [
            {
                "id": "casablanca",
                "name": "Casablanca",
                "country": "Morocco",
                "lat": 33.5731,
                "lon": -7.5898
            },
            {
                "id": "beni_mellal",
                "name": "Beni Mellal",
                "country": "Morocco",
                "lat": 32.3372,
                "lon": -6.3498
            },
            {
                "id": "sale",
                "name": "Salé",
                "country": "Morocco",
                "lat": 34.0531,
                "lon": -6.7985
            }
        ]
    }

@app.post("/forecast")
async def generate_forecast(city: str, days: int = 7, save_db: bool = False):
    """
    Generate weather forecast
    
    Args:
        city: City name (casablanca, beni_mellal, sale)
        days: Number of days (1-14)
        save_db: Save to database (optional, default: False)
    """
    
    # Validate and normalize city name
    city_lower = city.lower().replace(" ", "_")
    
    CITY_MAPPING = {
        "casablanca": "casablanca",
        "beni_mellal": "benimellal",
        "beni mellal": "benimellal",
        "sale": "sale",
        "salé": "sale"
    }
    
    if city_lower not in CITY_MAPPING:
        raise HTTPException(404, f"City '{city}' not found. Available: Casablanca, Beni Mellal, Salé")
    
    if days < 1 or days > 14:
        raise HTTPException(400, "Days must be between 1 and 14")
    
    logger.info(f"🚀 Generating forecast for {city}, {days} days")
    
    try:
        # Import forecast function
        from model.knoweldge_system.run_forecast import run_forecast
        from pathlib import Path
        
        # Map city to artifact path
        artifact_dir = CITY_MAPPING[city_lower]
        artifact_path = Path(f"model/knoweldge_system/artifacts/{artifact_dir}")
        
        if not artifact_path.exists():
            raise FileNotFoundError(f"Model artifacts not found at {artifact_path}")
        
        logger.info(f"📂 Loading model from {artifact_path}")
        
        # Generate predictions
        forecast_data = run_forecast(str(artifact_path))
        
        # Check for errors
        if forecast_data.get("error"):
            error_msg = forecast_data.get("message", "Unknown error")
            logger.error(f"❌ Forecast failed: {error_msg}")
            raise Exception(error_msg)
        
        logger.info(f"✅ Forecast generated successfully")
        
        # Extract forecast and limit to requested days
        forecast_list = forecast_data.get("forecast", [])[:days]
        
        # Convert nested format to flat format for frontend
        forecast_flat = []
        for day in forecast_list:
            flat_day = {"date": day["date"]}
            
            # Flatten nested structure
            for key, val in day.items():
                if key != "date":
                    if isinstance(val, dict) and "value" in val:
                        flat_day[key] = val["value"]
                    else:
                        flat_day[key] = val
            
            forecast_flat.append(flat_day)
        
        # Extract extreme events
        events_data = forecast_data.get("events", {})
        extreme_events = events_data.get("detailed_events", [])
        
        logger.info(f"📊 Detected {len(extreme_events)} extreme events")
        
        result = {
            "success": True,
            "city": city,
            "days": days,
            "forecast": forecast_flat,
            "extreme_events": extreme_events,
            "metadata": forecast_data.get("metadata", {}),
            "generated_at": datetime.utcnow().isoformat()
        }
        
        # Publish to Kafka if available and requested
        if KAFKA_AVAILABLE and kafka_producer:
            try:
                await publish_to_kafka(result)
                result["kafka_published"] = True
                logger.info("📤 Forecast published to Kafka")
            except Exception as e:
                logger.warning(f"⚠️ Kafka publish failed: {e}")
                result["kafka_published"] = False
        
        # Broadcast to WebSocket clients
        if websocket_clients:
            await broadcast_to_clients(result)
            logger.info(f"📡 Broadcast to {len(websocket_clients)} WebSocket clients")
        
        return result
        
    except FileNotFoundError as e:
        logger.error(f"❌ File not found: {e}")
        raise HTTPException(404, f"Model not found for {city}: {str(e)}")
    except Exception as e:
        logger.error(f"❌ Forecast error: {e}", exc_info=True)
        raise HTTPException(500, f"Forecast generation failed: {str(e)}")

@app.get("/streaming/status")
def streaming_status():
    """Get Kafka streaming status"""
    return {
        "kafka_available": KAFKA_AVAILABLE,
        "producer_active": kafka_producer is not None,
        "websocket_clients": len(websocket_clients),
        "status": "operational" if KAFKA_AVAILABLE else "disabled"
    }

@app.post("/streaming/start")
async def start_streaming(interval: int = 60):
    """
    Start Kafka producer for real-time weather data
    
    Args:
        interval: Seconds between updates (default: 60)
    """
    global kafka_producer
    
    if not KAFKA_AVAILABLE:
        raise HTTPException(503, "Kafka not available")
    
    if kafka_producer:
        return {"status": "already_running", "message": "Kafka producer already active"}
    
    try:
        from streaming.kafka_producer import WeatherDataProducer
        
        # City data with coordinates
        cities = [
            {"name": "Casablanca", "latitude": 33.5731, "longitude": -7.5898},
            {"name": "Beni Mellal", "latitude": 32.3372, "longitude": -6.3498},
            {"name": "Salé", "latitude": 34.0531, "longitude": -6.7985}
        ]
        
        kafka_producer = WeatherDataProducer(
            kafka_servers=['localhost:9093'],
            topic='weather-raw-data'
        )
        
        # Start background task
        asyncio.create_task(
            asyncio.to_thread(
                kafka_producer.produce_weather_stream,
                cities=cities,
                interval_seconds=interval,
                max_iterations=None  # Infinite
            )
        )
        
        logger.info("✅ Kafka producer started")
        return {
            "status": "started",
            "interval": interval,
            "cities": [c["name"] for c in cities],
            "topic": "weather-raw-data"
        }
    except Exception as e:
        logger.error(f"❌ Failed to start Kafka producer: {e}", exc_info=True)
        raise HTTPException(500, f"Kafka start failed: {str(e)}")

@app.post("/streaming/stop")
def stop_streaming():
    """Stop Kafka producer"""
    global kafka_producer
    
    if not kafka_producer:
        return {"status": "not_running", "message": "Kafka producer not active"}
    
    try:
        if hasattr(kafka_producer, 'producer'):
            kafka_producer.producer.close()
        kafka_producer = None
        logger.info("✅ Kafka producer stopped")
        return {"status": "stopped"}
    except Exception as e:
        logger.error(f"❌ Failed to stop Kafka producer: {e}")
        raise HTTPException(500, f"Kafka stop failed: {str(e)}")

@app.websocket("/ws/predictions")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time predictions
    
    Connect to receive live forecast updates
    """
    await websocket.accept()
    websocket_clients.append(websocket)
    logger.info(f"📡 WebSocket client connected. Total: {len(websocket_clients)}")
    
    try:
        # Send welcome message
        await websocket.send_json({
            "type": "connection",
            "message": "Connected to Weather Forecast Stream",
            "timestamp": datetime.utcnow().isoformat(),
            "kafka_enabled": KAFKA_AVAILABLE
        })
        
        # Keep connection alive
        while True:
            # Wait for messages from client (ping/pong)
            try:
                data = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=30.0
                )
                # Echo back
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat()
                })
            except asyncio.TimeoutError:
                # Send heartbeat
                await websocket.send_json({
                    "type": "heartbeat",
                    "timestamp": datetime.utcnow().isoformat()
                })
    
    except WebSocketDisconnect:
        websocket_clients.remove(websocket)
        logger.info(f"📡 WebSocket client disconnected. Remaining: {len(websocket_clients)}")
    except Exception as e:
        logger.error(f"❌ WebSocket error: {e}")
        if websocket in websocket_clients:
            websocket_clients.remove(websocket)

async def publish_to_kafka(data: dict):
    """Publish forecast data to Kafka"""
    if kafka_producer and hasattr(kafka_producer, 'producer'):
        kafka_producer.producer.send(
            'weather-predictions',
            key=data['city'],
            value=data
        )

async def broadcast_to_clients(data: dict):
    """Broadcast data to all WebSocket clients"""
    disconnected = []
    for client in websocket_clients:
        try:
            await client.send_json({
                "type": "forecast_update",
                "data": data,
                "timestamp": datetime.utcnow().isoformat()
            })
        except Exception as e:
            logger.warning(f"Failed to send to client: {e}")
            disconnected.append(client)
    
    # Remove disconnected clients
    for client in disconnected:
        websocket_clients.remove(client)

@app.get("/knowledge/status")
def knowledge_status():
    """Knowledge engineering modules status"""
    try:
        from model.knowledge_engineering.fuzzy_logic import FUZZY_AVAILABLE
        fuzzy = FUZZY_AVAILABLE
    except:
        fuzzy = False
    
    try:
        from model.knowledge_engineering.ontology import OWLREADY_AVAILABLE
        ontology = OWLREADY_AVAILABLE
    except:
        ontology = False
    
    try:
        from model.knowledge_engineering.knowledge_graph import NEO4J_AVAILABLE
        kg = NEO4J_AVAILABLE
    except:
        kg = False
    
    return {
        "fuzzy_logic": fuzzy,
        "ontology": ontology,
        "knowledge_graph": kg,
        "streaming": KAFKA_AVAILABLE,
        "websocket": True
    }

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup (non-blocking)"""
    logger.info("🚀 Weather Forecast API starting...")
    logger.info(f"   - LSTM Model: ✅")
    logger.info(f"   - Extreme Events: ✅")
    logger.info(f"   - Kafka Streaming: {'✅' if KAFKA_AVAILABLE else '⚠️ Disabled'}")
    logger.info(f"   - WebSocket: ✅")
    logger.info("✅ API ready on port 8888")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global kafka_producer
    
    if kafka_producer:
        try:
            kafka_producer.producer.close()
            logger.info("✅ Kafka producer closed")
        except:
            pass
    
    # Close all WebSocket connections
    for client in websocket_clients:
        try:
            await client.close()
        except:
            pass
    
    logger.info("✅ API shutdown complete")

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting Weather Forecast API with Kafka support on port 8888")
    uvicorn.run(app, host="0.0.0.0", port=8888, log_level="info")
