"""
WebSocket API for Real-Time Weather Predictions Streaming.

Provides WebSocket endpoint that streams predictions from Kafka
to connected frontend clients in real-time.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from kafka import KafkaConsumer
import json
import logging
import asyncio
from typing import Set
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Kulxi Streaming API")


class ConnectionManager:
    """Manages WebSocket connections for broadcasting predictions."""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"✓ Client connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.discard(websocket)
        logger.info(f"✗ Client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients."""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to client: {e}")
                disconnected.add(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            self.disconnect(conn)


manager = ConnectionManager()


class KafkaStreamListener:
    """Background task that listens to Kafka and broadcasts to WebSocket clients."""
    
    def __init__(self, kafka_servers="localhost:9093", topic="weather-predictions"):
        self.kafka_servers = kafka_servers
        self.topic = topic
        self.consumer = None
        self.running = False
    
    def start_consumer(self):
        """Initialize Kafka consumer."""
        try:
            self.consumer = KafkaConsumer(
                self.topic,
                bootstrap_servers=[self.kafka_servers],
                auto_offset_reset='latest',  # Only new messages
                enable_auto_commit=True,
                group_id='websocket-streaming-group',
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                consumer_timeout_ms=1000  # Check every second
            )
            logger.info(f"✓ Kafka consumer connected to {self.kafka_servers}")
            logger.info(f"   Listening to topic: {self.topic}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Kafka: {e}")
            return False
    
    async def listen_and_broadcast(self):
        """Main loop: consume from Kafka and broadcast to WebSocket clients."""
        logger.info("🚀 Starting Kafka listener for WebSocket broadcasting...")
        
        if not self.start_consumer():
            logger.error("Cannot start Kafka consumer. Streaming disabled.")
            return
        
        self.running = True
        message_count = 0
        
        try:
            while self.running:
                try:
                    # Consume messages from Kafka
                    for message in self.consumer:
                        if not self.running:
                            break
                        
                        prediction = message.value
                        message_count += 1
                        
                        # Add streaming metadata
                        streaming_message = {
                            "type": "prediction",
                            "data": prediction,
                            "streamed_at": datetime.utcnow().isoformat(),
                            "message_count": message_count
                        }
                        
                        # Broadcast to all connected clients
                        if manager.active_connections:
                            await manager.broadcast(streaming_message)
                            logger.info(
                                f"📡 Broadcasted prediction for {prediction.get('city', 'Unknown')} "
                                f"to {len(manager.active_connections)} clients"
                            )
                    
                    # Give other tasks a chance to run
                    await asyncio.sleep(0.1)
                
                except Exception as e:
                    logger.error(f"Error in Kafka consumer loop: {e}")
                    await asyncio.sleep(1)  # Wait before retrying
        
        finally:
            if self.consumer:
                self.consumer.close()
                logger.info("✓ Kafka consumer closed")
    
    def stop(self):
        """Stop the listener."""
        self.running = False


# Global listener instance
kafka_listener = KafkaStreamListener()


@app.on_event("startup")
async def startup_event():
    """Start Kafka listener on application startup."""
    asyncio.create_task(kafka_listener.listen_and_broadcast())


@app.on_event("shutdown")
async def shutdown_event():
    """Stop Kafka listener on application shutdown."""
    kafka_listener.stop()


@app.websocket("/ws/predictions")
async def websocket_predictions(websocket: WebSocket):
    """
    WebSocket endpoint for real-time weather predictions.
    
    Clients connect to this endpoint to receive live predictions
    as they are processed by the Kafka consumer.
    
    Message format:
    {
        "type": "prediction",
        "data": {
            "city": "Casablanca",
            "timestamp": "2026-01-04T13:00",
            "fuzzy_assessment": {
                "severity_score": 30.0,
                "severity_label": "LOW",
                "description": "...",
                "memberships": {...}
            },
            "source_data": {...},
            "processed_at": "2026-01-04T13:00:05",
            "ingested_at": "2026-01-04T13:00:00"
        },
        "streamed_at": "2026-01-04T13:00:06",
        "message_count": 42
    }
    """
    await manager.connect(websocket)
    
    try:
        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to Kulxi real-time predictions stream",
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Keep connection alive and handle incoming messages
        while True:
            try:
                # Wait for client messages (e.g., ping/pong)
                data = await websocket.receive_text()
                
                # Handle ping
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
        manager.disconnect(websocket)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "streaming-api",
        "active_connections": len(manager.active_connections),
        "kafka_listener_running": kafka_listener.running,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/stats")
async def streaming_stats():
    """Get streaming statistics."""
    return {
        "active_websocket_connections": len(manager.active_connections),
        "kafka_listener_status": "running" if kafka_listener.running else "stopped",
        "kafka_topic": kafka_listener.topic,
        "kafka_servers": kafka_listener.kafka_servers
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8082, log_level="info")
