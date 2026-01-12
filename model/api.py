"""FastAPI weather forecasting API with PostgreSQL persistence and Knowledge Engineering."""
from fastapi import FastAPI, HTTPException, status, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, date
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import text
import logging
import asyncio

# Import forecast function
from model.knoweldge_system.run_forecast import run_forecast

# Import database modules
from model.database import get_db, engine, Base
from model import crud

# Import knowledge engineering modules
try:
    from model.knowledge_engineering.fuzzy_logic import WeatherFuzzySystem, FUZZY_AVAILABLE
    from model.knowledge_engineering.ontology import WeatherOntology, OWLREADY_AVAILABLE
    from model.knowledge_engineering.knowledge_graph import WeatherKnowledgeGraph, NEO4J_AVAILABLE
    KNOWLEDGE_ENGINEERING_ENABLED = True
except ImportError:
    KNOWLEDGE_ENGINEERING_ENABLED = False
    FUZZY_AVAILABLE = False
    OWLREADY_AVAILABLE = False
    NEO4J_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Weather Forecast API",
    description="LSTM-based weather forecasting with extreme event detection",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Artifact paths (mounted from host in Docker)
ARTIFACTS = {
    "casablanca": Path("model/knoweldge_system/artifacts/casablanca"),
    "benimellal": Path("model/knoweldge_system/artifacts/benimellal"),
    "sale": Path("model/knoweldge_system/artifacts/sale")
}


# Pydantic models
class ForecastRequest(BaseModel):
    city_name: str
    include_events: bool = True


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    available_cities: list[str]
    model_version: str


@app.get("/")
def root():
    """API root endpoint."""
    return {
        "name": "Weather Forecast API",
        "version": "1.0.0",
        "description": "LSTM weather forecasting with extreme event detection",
        "endpoints": {
            "health": "/health",
            "forecast": "/forecast (POST)",
            "cities": "/cities",
            "docs": "/docs"
        }
    }


@app.get("/ping")
def ping():
    """Simple ping endpoint without dependencies."""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@app.get("/health", response_model=HealthResponse)
def health(db: Session = Depends(get_db)):
    """Health check endpoint with database status."""
    logger.info("Health check requested")
    
    # Check database connection
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        db_status = "disconnected"
    
    # Check artifact availability
    available_cities = []
    for city, path in ARTIFACTS.items():
        if path.exists():
            required_files = ["best_lstm_model.pt", "feature_scaler_bundle.pkl", 
                            "target_scalers.pkl", "weather.csv"]
            if all((path / f).exists() for f in required_files):
                available_cities.append(city)
    
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "available_cities": available_cities,
        "model_version": "WeatherLSTM-v1"
    }


@app.post("/forecast")
def forecast(req: ForecastRequest, db: Session = Depends(get_db)):
    """Generate 7-day weather forecast and save to database."""
    city_name = req.city_name.lower().strip()
    
    logger.info(f"Forecast requested for city: {city_name}")
    
    if city_name not in ARTIFACTS:
        logger.warning(f"Unknown city requested: {city_name}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "Unknown city",
                "message": f"City '{city_name}' not recognized",
                "available_cities": list(ARTIFACTS.keys())
            }
        )

    artifact_path = ARTIFACTS[city_name]

    if not artifact_path.exists():
        logger.error(f"Artifact path not found: {artifact_path}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "Artifacts not found",
                "message": f"Model artifacts for '{city_name}' are missing"
            }
        )
    
    # Check for required files
    required_files = ["best_lstm_model.pt", "feature_scaler_bundle.pkl", 
                     "target_scalers.pkl", "weather.csv"]
    missing_files = [f for f in required_files if not (artifact_path / f).exists()]
    
    if missing_files:
        logger.error(f"Missing required files for {city_name}: {missing_files}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "Incomplete artifacts",
                "message": f"Missing required files: {missing_files}"
            }
        )

    try:
        logger.info(f"Running forecast for {city_name}...")
        result = run_forecast(str(artifact_path))
        logger.info(f"Forecast completed successfully for {city_name}")
        
        # Save to database
        try:
            # Get or create city
            city = crud.get_city_by_name(db, city_name)
            if not city:
                logger.info(f"Creating city entry for {city_name}")
                city = crud.create_city(db, city_name)
            
            # Extract forecast start date from result
            forecast_start = result["metadata"]["forecast_period"]["start"]
            forecast_date = datetime.strptime(forecast_start, "%Y-%m-%d").date()
            
            # Save forecast to database
            db_forecast = crud.create_forecast(
                db=db,
                city_id=city.id,
                forecast_date=forecast_date,
                forecast_data=result["forecast"],
                events_data=result.get("events"),
                metadata=result["metadata"],
                model_version=result["metadata"].get("model", "WeatherLSTM-v1"),
                horizon_days=result["metadata"].get("horizon_days", 7)
            )
            
            # Save extreme events
            if "events" in result and "detailed_events" in result["events"]:
                for event in result["events"]["detailed_events"]:
                    event_date = datetime.strptime(event["date"], "%Y-%m-%d").date()
                    crud.create_weather_event(
                        db=db,
                        forecast_id=db_forecast.id,
                        city_id=city.id,
                        event_type=event["type"],
                        severity=event["severity"],
                        start_date=event_date,
                        end_date=event_date,  # Single day event
                        duration_days=1,
                        description=event["description"],
                        recommendations=event.get("recommendations", []),
                        confidence=event.get("confidence"),
                        event_data=event
                    )
            
            # Update city last forecast time
            crud.update_city_forecast_time(db, city.id)
            
            logger.info(f"Forecast saved to database for {city_name}")
            
        except Exception as db_error:
            logger.error(f"Database save failed (non-fatal): {db_error}")
            # Don't fail the request if DB save fails
        
        return result
        
    except Exception as e:
        logger.error(f"Forecast generation failed for {city_name}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Forecast generation failed",
                "message": str(e)
            }
        )


@app.get("/cities")
def list_cities():
    """List available cities."""
    cities_info = []
    
    for city, path in ARTIFACTS.items():
        exists = path.exists()
        if exists:
            required_files = ["best_lstm_model.pt", "feature_scaler_bundle.pkl", 
                            "target_scalers.pkl", "weather.csv"]
            complete = all((path / f).exists() for f in required_files)
            status_str = "ready" if complete else "incomplete"
        else:
            status_str = "missing"
        
        cities_info.append({
            "city": city,
            "status": status_str,
            "path": str(path)
        })
    
    return {"cities": cities_info}


# ============================================================================
# KNOWLEDGE ENGINEERING ENDPOINTS
# ============================================================================

@app.get("/knowledge/status")
def knowledge_engineering_status():
    """Get knowledge engineering module availability status."""
    return {
        "knowledge_engineering_enabled": KNOWLEDGE_ENGINEERING_ENABLED,
        "modules": {
            "fuzzy_logic": {
                "available": FUZZY_AVAILABLE,
                "description": "Fuzzy logic severity classification"
            },
            "ontology": {
                "available": OWLREADY_AVAILABLE,
                "description": "OWL/RDF semantic knowledge representation"
            },
            "knowledge_graph": {
                "available": NEO4J_AVAILABLE,
                "description": "Neo4j graph-based pattern analysis"
            }
        },
        "installation_instructions": {
            "fuzzy_logic": "pip install scikit-fuzzy",
            "ontology": "pip install owlready2 rdflib",
            "knowledge_graph": "pip install neo4j + docker run neo4j"
        }
    }


@app.post("/knowledge/fuzzy-evaluation")
def evaluate_fuzzy_severity(temperature: float, wind_speed: float, precipitation: float):
    """
    Evaluate weather severity using fuzzy logic.
    
    Args:
        temperature: Temperature in °C
        wind_speed: Wind speed in m/s
        precipitation: Precipitation in mm
    """
    if not FUZZY_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Fuzzy logic module not available. Install scikit-fuzzy."
        )
    
    try:
        fuzzy_system = WeatherFuzzySystem()
        result = fuzzy_system.evaluate_weather_severity(temperature, wind_speed, precipitation)
        return {
            "status": "success",
            "input": {
                "temperature": temperature,
                "wind_speed": wind_speed,
                "precipitation": precipitation
            },
            "fuzzy_assessment": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Fuzzy evaluation failed: {str(e)}"
        )


@app.get("/knowledge/ontology/stats")
def get_ontology_stats():
    """Get weather ontology statistics."""
    if not OWLREADY_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Ontology module not available. Install owlready2."
        )
    
    try:
        ontology = WeatherOntology()
        stats = ontology.get_ontology_stats()
        return {
            "status": "success",
            "ontology_stats": stats
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ontology stats failed: {str(e)}"
        )


@app.get("/knowledge/graph/stats")
def get_knowledge_graph_stats():
    """Get knowledge graph statistics."""
    if not NEO4J_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph not available. Install neo4j driver and start Neo4j."
        )
    
    try:
        kg = WeatherKnowledgeGraph()
        stats = kg.get_graph_stats()
        kg.close()
        return {
            "status": "success",
            "graph_stats": stats
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Knowledge graph stats failed: {str(e)}"
        )


@app.get("/knowledge/patterns/{city_name}")
def get_weather_patterns(city_name: str):
    """
    Get weather event patterns for a city from knowledge graph.
    
    Args:
        city_name: City name (casablanca, benimellal, sale)
    """
    if not NEO4J_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph not available."
        )
    
    try:
        kg = WeatherKnowledgeGraph()
        patterns = kg.get_event_patterns(city_name.title())
        correlations = kg.get_event_correlations()
        kg.close()
        
        return {
            "status": "success",
            "city": city_name,
            "event_patterns": patterns,
            "event_correlations": correlations
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pattern analysis failed: {str(e)}"
        )


# ============================================================================
# WebSocket Streaming Endpoints
# ============================================================================

# Import WebSocket streaming support
try:
    from kafka import KafkaConsumer
    import json
    from typing import Set
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False
    logger.warning("Kafka not available - WebSocket streaming disabled")


class StreamingConnectionManager:
    """Manages WebSocket connections for real-time predictions."""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept and register a WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"✓ WebSocket client connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.discard(websocket)
        logger.info(f"✗ WebSocket client disconnected. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to WebSocket client: {e}")
                disconnected.add(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)


streaming_manager = StreamingConnectionManager()
kafka_task = None


async def kafka_streaming_task():
    """Background task that consumes Kafka and broadcasts to WebSocket clients."""
    if not KAFKA_AVAILABLE:
        logger.warning("Kafka not available - streaming task disabled")
        return
    
    logger.info("🚀 Starting Kafka streaming task...")
    
    try:
        consumer = KafkaConsumer(
            'weather-predictions',
            bootstrap_servers=['localhost:9092'],  # Fixed: was 9093, should be 9092
            auto_offset_reset='latest',
            enable_auto_commit=True,
            group_id='fastapi-websocket-group',
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            consumer_timeout_ms=1000
        )
        logger.info("✓ Kafka consumer connected for WebSocket streaming")
        
        message_count = 0
        while True:
            try:
                for message in consumer:
                    prediction = message.value
                    message_count += 1
                    
                    # Broadcast to WebSocket clients
                    if streaming_manager.active_connections:
                        streaming_msg = {
                            "type": "prediction",
                            "data": prediction,
                            "streamed_at": datetime.utcnow().isoformat(),
                            "count": message_count
                        }
                        await streaming_manager.broadcast(streaming_msg)
                        logger.info(
                            f"📡 Broadcasted {prediction.get('city', 'Unknown')} "
                            f"to {len(streaming_manager.active_connections)} clients"
                        )
                
                await asyncio.sleep(0.1)
            
            except Exception as e:
                logger.error(f"Kafka streaming error: {e}")
                await asyncio.sleep(1)
    
    except Exception as e:
        logger.error(f"Failed to start Kafka consumer: {e}")
        logger.info("API will continue without Kafka streaming")
        # Don't raise - let API continue without streaming
        return
    finally:
        if 'consumer' in locals():
            consumer.close()


@app.on_event("startup")
async def startup_streaming():
    """Start Kafka streaming task on API startup."""
    # Minimal startup - no blocking operations
    logger.info("✅ API started successfully!")
    return
    # Kafka disabled for fast startup
    # if KAFKA_AVAILABLE:
    #     try:
    #         kafka_task = asyncio.create_task(kafka_streaming_task())
    #         logger.info("✓ Kafka streaming task started")
    #     except Exception as e:
    #         logger.warning(f"Kafka streaming task failed to start: {e}. API will continue without streaming.")


@app.websocket("/ws/predictions")
async def websocket_predictions(websocket: WebSocket):
    """
    WebSocket endpoint for real-time weather predictions.
    
    Connect to receive live predictions from Kafka stream.
    
    Example (JavaScript):
        const ws = new WebSocket('ws://localhost:8081/ws/predictions');
        ws.onmessage = (event) => {
            const prediction = JSON.parse(event.data);
            console.log(prediction);
        };
    """
    await streaming_manager.connect(websocket)
    
    try:
        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to Kulxi real-time predictions",
            "timestamp": datetime.utcnow().isoformat(),
            "kafka_available": KAFKA_AVAILABLE
        })
        
        # Keep connection alive
        while True:
            try:
                data = await websocket.receive_text()
                
                # Handle ping/pong
                if data == "ping":
                    await websocket.send_json({
                        "type": "pong",
                        "timestamp": datetime.utcnow().isoformat()
                    })
            
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                break
    
    finally:
        streaming_manager.disconnect(websocket)


@app.get("/streaming/status")
def streaming_status():
    """Get real-time streaming status."""
    return {
        "kafka_available": KAFKA_AVAILABLE,
        "active_websocket_connections": len(streaming_manager.active_connections),
        "streaming_task_running": kafka_task is not None and not kafka_task.done() if kafka_task else False
    }


# ============================================================================
# Authentication Endpoints (JWT)
# ============================================================================

try:
    from model.auth import (
        authenticate_user, create_access_token, get_current_active_user,
        Token, User, ACCESS_TOKEN_EXPIRE_MINUTES
    )
    from fastapi.security import OAuth2PasswordRequestForm
    AUTH_AVAILABLE = True
except ImportError:
    AUTH_AVAILABLE = False
    logger.warning("Authentication module not available")


if AUTH_AVAILABLE:
    @app.post("/token", response_model=Token)
    async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
        """
        OAuth2 compatible token login.
        
        Get an access token for future requests.
        """
        user = authenticate_user(db, form_data.username, form_data.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username}, expires_delta=access_token_expires
        )
        return {"access_token": access_token, "token_type": "bearer"}


    @app.get("/users/me", response_model=User)
    async def read_users_me(current_user: User = Depends(get_current_active_user)):
        """Get current user information."""
        return current_user


    @app.post("/register")
    async def register_user(username: str, password: str, email: str = None, db: Session = Depends(get_db)):
        """
        Register a new user.
        
        Creates a new user account with hashed password.
        """
        from model import crud
        from model.auth import get_password_hash
        
        # Check if user exists
        existing_user = crud.get_user_by_username(db, username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered"
            )
        
        # Create new user
        hashed_password = get_password_hash(password)
        user = crud.create_user(db, username=username, email=email, hashed_password=hashed_password)
        
        return {"message": "User created successfully", "username": user.username}
