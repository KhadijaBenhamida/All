"""
Minimal FastAPI - No database blocking
Quick start for testing frontend
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
from pathlib import Path
import logging
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(title="Weather Forecast API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class ForecastRequest(BaseModel):
    city_name: str
    days: int = 7

@app.get("/")
def root():
    return {
        "name": "Weather Forecast API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "ping": "/ping",
            "cities": "/cities",
            "forecast": "/forecast (POST)",
            "docs": "/docs"
        }
    }

@app.get("/ping")
def ping():
    """Quick health check"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/cities")
def get_cities():
    """List available cities"""
    return {
        "cities": [
            {"id": "casablanca", "name": "Casablanca", "country": "Morocco"},
            {"id": "beni_mellal", "name": "Beni Mellal", "country": "Morocco"},
            {"id": "sale", "name": "Salé", "country": "Morocco"}
        ]
    }

@app.post("/forecast")
def generate_forecast(city: str, days: int = 7):
    """Generate weather forecast"""
    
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
        
        return {
            "success": True,
            "city": city,
            "days": days,
            "forecast": forecast_flat,
            "extreme_events": extreme_events,
            "metadata": forecast_data.get("metadata", {}),
            "generated_at": datetime.utcnow().isoformat()
        }
        
    except FileNotFoundError as e:
        logger.error(f"❌ File not found: {e}")
        raise HTTPException(404, f"Model not found for {city}: {str(e)}")
    except Exception as e:
        logger.error(f"❌ Forecast error: {e}", exc_info=True)
        raise HTTPException(500, f"Forecast generation failed: {str(e)}")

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
        "streaming": False
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting Weather Forecast API on port 8888")
    uvicorn.run(app, host="0.0.0.0", port=8888, log_level="info")
