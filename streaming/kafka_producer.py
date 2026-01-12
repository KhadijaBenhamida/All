"""
Kafka Producer for Real-Time Weather Data Ingestion.

Fetches weather data from OpenMeteo API and streams it to Kafka
for real-time processing by Spark Streaming.
"""

from kafka import KafkaProducer
import json
import time
import requests
from datetime import datetime
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WeatherDataProducer:
    """Kafka producer for streaming weather data."""
    
    def __init__(self, 
                 kafka_servers=['localhost:9093'],
                 topic='weather-raw-data'):
        self.topic = topic
        logger.info(f"Initializing Kafka producer for topic '{topic}'...")
        
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=kafka_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',
                retries=3,
                max_in_flight_requests_per_connection=1
            )
            logger.info(f"✓ Kafka producer connected to {kafka_servers}")
        except Exception as e:
            logger.error(f"✗ Kafka connection failed: {e}")
            raise
    
    def fetch_weather_data(self, city_name, latitude, longitude):
        """Fetch real-time weather data from OpenMeteo API."""
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,precipitation,wind_speed_10m,pressure_msl,relative_humidity_2m",
                "hourly": "temperature_2m,precipitation,wind_speed_10m",
                "timezone": "Africa/Casablanca"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Extract current weather
            current = data.get("current", {})
            weather_record = {
                "city": city_name,
                "latitude": latitude,
                "longitude": longitude,
                "timestamp": current.get("time", datetime.utcnow().isoformat()),
                "temperature": current.get("temperature_2m", 0),
                "precipitation": current.get("precipitation", 0),
                "wind_speed": current.get("wind_speed_10m", 0),
                "pressure": current.get("pressure_msl", 1013),
                "humidity": current.get("relative_humidity_2m", 50),
                "ingested_at": datetime.utcnow().isoformat(),
                "source": "openmeteo"
            }
            
            return weather_record
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed for {city_name}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error fetching weather data for {city_name}: {e}")
            return None
    
    def produce_weather_stream(self, cities, interval_seconds=60, max_iterations=None):
        """
        Continuously produce weather data to Kafka.
        
        Args:
            cities: List of city dictionaries with name, lat, lon
            interval_seconds: Seconds between each batch
            max_iterations: Maximum iterations (None = infinite)
        """
        logger.info(f"🚀 Starting weather data stream to topic '{self.topic}'")
        logger.info(f"   Cities: {[c['name'] for c in cities]}")
        logger.info(f"   Interval: {interval_seconds}s")
        
        iteration = 0
        
        try:
            while True:
                if max_iterations and iteration >= max_iterations:
                    logger.info(f"Reached max iterations ({max_iterations})")
                    break
                
                iteration += 1
                batch_start = time.time()
                successful = 0
                failed = 0
                
                for city in cities:
                    weather_data = self.fetch_weather_data(
                        city_name=city['name'],
                        latitude=city['lat'],
                        longitude=city['lon']
                    )
                    
                    if weather_data:
                        try:
                            # Send to Kafka with city name as key for partitioning
                            future = self.producer.send(
                                self.topic,
                                key=city['name'],
                                value=weather_data
                            )
                            
                            # Wait for confirmation
                            record_metadata = future.get(timeout=10)
                            
                            logger.info(
                                f"✓ [{iteration}] {city['name']}: "
                                f"{weather_data['temperature']:.1f}°C, "
                                f"{weather_data['wind_speed']:.1f}m/s, "
                                f"{weather_data['precipitation']:.1f}mm "
                                f"(partition={record_metadata.partition})"
                            )
                            successful += 1
                            
                        except Exception as e:
                            logger.error(f"✗ Failed to send {city['name']}: {e}")
                            failed += 1
                    else:
                        failed += 1
                
                # Flush to ensure all messages are sent
                self.producer.flush()
                
                batch_time = time.time() - batch_start
                logger.info(
                    f"📊 Batch {iteration}: {successful} sent, {failed} failed "
                    f"({batch_time:.2f}s)"
                )
                
                # Sleep until next batch
                sleep_time = max(0, interval_seconds - batch_time)
                if sleep_time > 0:
                    time.sleep(sleep_time)
        
        except KeyboardInterrupt:
            logger.info("\n⏹️  Stopping producer (KeyboardInterrupt)...")
        except Exception as e:
            logger.error(f"Producer error: {e}", exc_info=True)
        finally:
            self.close()
    
    def close(self):
        """Close producer connection."""
        if self.producer:
            logger.info("Closing Kafka producer...")
            self.producer.close()
            logger.info("✓ Producer closed")


# Moroccan cities configuration
MOROCCAN_CITIES = [
    {"name": "Casablanca", "lat": 33.5731, "lon": -7.5898},
    {"name": "BeniMellal", "lat": 32.3372, "lon": -6.3498},
    {"name": "Sale", "lat": 34.0531, "lon": -6.7985},
]


def main():
    """Main entry point for weather data producer."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Kafka Weather Data Producer')
    parser.add_argument(
        '--kafka-servers',
        default='localhost:9093',
        help='Kafka bootstrap servers (default: localhost:9093)'
    )
    parser.add_argument(
        '--topic',
        default='weather-raw-data',
        help='Kafka topic name (default: weather-raw-data)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='Seconds between data fetches (default: 60)'
    )
    parser.add_argument(
        '--max-iterations',
        type=int,
        default=None,
        help='Maximum iterations (default: infinite)'
    )
    
    args = parser.parse_args()
    
    # Initialize producer
    producer = WeatherDataProducer(
        kafka_servers=[args.kafka_servers],
        topic=args.topic
    )
    
    # Start streaming
    producer.produce_weather_stream(
        cities=MOROCCAN_CITIES,
        interval_seconds=args.interval,
        max_iterations=args.max_iterations
    )


if __name__ == '__main__':
    main()
