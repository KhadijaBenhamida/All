"""
Simple Kafka Consumer for Real-Time Weather Predictions.

Lightweight consumer that processes weather data with fuzzy logic
without requiring Spark infrastructure.
"""

from kafka import KafkaConsumer, KafkaProducer
import json
import logging
import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.knowledge_engineering.fuzzy_logic import WeatherFuzzySystem, FUZZY_AVAILABLE

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SimpleWeatherProcessor:
    """Simple Kafka consumer with fuzzy logic processing."""
    
    def __init__(self, 
                 kafka_servers="localhost:9093",
                 input_topic="weather-raw-data",
                 output_topic="weather-predictions",
                 consumer_group="kulxi-weather-consumer"):
        
        self.kafka_servers = kafka_servers
        self.input_topic = input_topic
        self.output_topic = output_topic
        
        logger.info("Initializing Simple Weather Processor...")
        
        # Initialize fuzzy logic
        if FUZZY_AVAILABLE:
            self.fuzzy_system = WeatherFuzzySystem()
            logger.info("✓ Fuzzy logic system loaded")
        else:
            self.fuzzy_system = None
            logger.warning("⚠️  Fuzzy logic not available")
        
        # Initialize Kafka consumer
        logger.info(f"Connecting to Kafka at {kafka_servers}...")
        self.consumer = KafkaConsumer(
            input_topic,
            bootstrap_servers=[kafka_servers],
            auto_offset_reset='earliest',
            enable_auto_commit=False,
            group_id=None,  # Standalone consumer
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            consumer_timeout_ms=10000  # Exit after 10s of no messages
        )
        
        # Initialize Kafka producer
        self.producer = KafkaProducer(
            bootstrap_servers=[kafka_servers],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: k.encode('utf-8') if k else None
        )
        
        logger.info(f"✓ Connected to Kafka")
        logger.info(f"   Input: {input_topic}")
        logger.info(f"   Output: {output_topic}")
    
    def process_weather_data(self, data):
        """Process weather data with fuzzy logic."""
        
        city = data.get("city", "Unknown")
        temperature = data.get("temperature", 20.0)
        wind_speed = data.get("wind_speed", 0.0)
        precipitation = data.get("precipitation", 0.0)
        
        # Apply fuzzy logic if available
        if self.fuzzy_system:
            try:
                result = self.fuzzy_system.evaluate_weather_severity(
                    temperature=temperature,
                    wind_speed=wind_speed,
                    precipitation=precipitation
                )
                
                severity_score = result["severity_score"]
                severity_label = result["severity_label"]
                description = result["linguistic_description"]
                
                logger.info(
                    f"🔍 {city}: {temperature}°C, {wind_speed}m/s, {precipitation}mm "
                    f"→ {severity_label} ({severity_score:.1f}/100)"
                )
            except Exception as e:
                logger.error(f"Fuzzy logic error for {city}: {e}")
                severity_score = 0.0
                severity_label = "ERROR"
                description = f"Fuzzy error: {e}"
                result = {}
        else:
            severity_score = 0.0
            severity_label = "UNKNOWN"
            description = "Fuzzy logic not available"
            result = {}
        
        # Create prediction output
        prediction = {
            "city": city,
            "timestamp": data.get("timestamp"),
            "source_data": {
                "temperature": temperature,
                "wind_speed": wind_speed,
                "precipitation": precipitation,
                "pressure": data.get("pressure"),
                "humidity": data.get("humidity")
            },
            "fuzzy_assessment": {
                "severity_score": severity_score,
                "severity_label": severity_label,
                "description": description,
                "memberships": result.get("fuzzy_memberships", {})
            },
            "processed_at": datetime.utcnow().isoformat(),
            "ingested_at": data.get("ingested_at")
        }
        
        return prediction
    
    def run(self):
        """Start consuming and processing messages."""
        
        logger.info("🚀 Starting message processing...")
        logger.info("   Press Ctrl+C to stop")
        
        message_count = 0
        
        try:
            for message in self.consumer:
                try:
                    # Process weather data
                    weather_data = message.value
                    prediction = self.process_weather_data(weather_data)
                    
                    # Send to output topic
                    city = prediction["city"]
                    self.producer.send(
                        self.output_topic,
                        key=city,
                        value=prediction
                    )
                    
                    message_count += 1
                    
                    if message_count % 3 == 0:
                        logger.info(f"📊 Processed {message_count} messages")
                
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    continue
            
            # Consumer timed out (no more messages)
            logger.info(f"✓ Finished processing {message_count} messages (no more data)")
            
        except KeyboardInterrupt:
            logger.info("⏹️  Stopping processor...")
        
        finally:
            self.consumer.close()
            self.producer.close()
            logger.info(f"✓ Processed total: {message_count} messages")


def main():
    """Main entry point."""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Simple Kafka Weather Consumer")
    parser.add_argument("--kafka-servers", default="localhost:9093",
                       help="Kafka bootstrap servers")
    parser.add_argument("--input-topic", default="weather-raw-data",
                       help="Input topic name")
    parser.add_argument("--output-topic", default="weather-predictions",
                       help="Output topic name")
    parser.add_argument("--consumer-group", default="kulxi-weather-consumer",
                       help="Kafka consumer group")
    
    args = parser.parse_args()
    
    processor = SimpleWeatherProcessor(
        kafka_servers=args.kafka_servers,
        input_topic=args.input_topic,
        output_topic=args.output_topic,
        consumer_group=args.consumer_group
    )
    
    processor.run()


if __name__ == "__main__":
    main()
