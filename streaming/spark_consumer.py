"""
Spark Streaming Consumer for Real-Time Weather Predictions.

Consumes weather data from Kafka, applies fuzzy logic and LSTM predictions,
and produces results to output topic.
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import logging
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Import knowledge engineering (optional, degrades gracefully)
try:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from model.knowledge_engineering.fuzzy_logic import WeatherFuzzySystem, FUZZY_AVAILABLE
    logger.info("✓ Fuzzy logic system available")
except:
    FUZZY_AVAILABLE = False
    logger.warning("⚠️  Fuzzy logic not available")


class WeatherStreamProcessor:
    """Spark Streaming processor for real-time weather predictions."""
    
    def __init__(self, 
                 kafka_servers="localhost:9093",
                 input_topic="weather-raw-data",
                 output_topic="weather-predictions"):
        
        self.kafka_servers = kafka_servers
        self.input_topic = input_topic
        self.output_topic = output_topic
        
        logger.info("Initializing Spark Streaming...")
        
        # Initialize Spark Session
        self.spark = SparkSession.builder \
            .appName("KulxiWeatherStreamingML") \
            .config("spark.jars.packages", 
                   "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
            .config("spark.sql.streaming.checkpointLocation", 
                   "C:/Users/Khadi/projet_kulxi/streaming/checkpoints") \
            .config("spark.sql.adaptive.enabled", "true") \
            .getOrCreate()
        
        self.spark.sparkContext.setLogLevel("WARN")
        logger.info("✓ Spark session created")
        
        # Initialize fuzzy logic system
        if FUZZY_AVAILABLE:
            try:
                self.fuzzy_system = WeatherFuzzySystem()
                logger.info("✓ Fuzzy logic system initialized")
            except Exception as e:
                logger.warning(f"⚠️  Fuzzy logic init failed: {e}")
                self.fuzzy_system = None
        else:
            self.fuzzy_system = None
    
    def process_batch(self, batch_df, batch_id):
        """Process each micro-batch of weather data."""
        try:
            if batch_df.isEmpty():
                return
            
            logger.info(f"📦 Processing batch {batch_id} with {batch_df.count()} records")
            
            # Show sample data
            batch_df.select("city", "temperature", "wind_speed", "precipitation").show(5, truncate=False)
            
            # Apply fuzzy logic severity assessment
            if self.fuzzy_system:
                # Register UDF for fuzzy evaluation
                def evaluate_severity(temp, wind, precip):
                    try:
                        result = self.fuzzy_system.evaluate_weather_severity(
                            float(temp), float(wind), float(precip)
                        )
                        return json.dumps({
                            "severity_score": result['severity_score'],
                            "severity_label": result['severity_label'],
                            "description": result['linguistic_description'],
                            "color": result['color']
                        })
                    except Exception as e:
                        return json.dumps({"error": str(e)})
                
                # Register UDF
                severity_udf = udf(evaluate_severity, StringType())
                
                # Add severity column
                enhanced_df = batch_df.withColumn(
                    "fuzzy_severity",
                    severity_udf(
                        col("temperature"),
                        col("wind_speed"),
                        col("precipitation")
                    )
                )
                
                # Add processing metadata
                result_df = enhanced_df \
                    .withColumn("processed_at", current_timestamp()) \
                    .withColumn("batch_id", lit(batch_id))
                
                # Show results
                logger.info("📊 Fuzzy severity assessments:")
                result_df.select(
                    "city", "temperature", "fuzzy_severity"
                ).show(5, truncate=False)
                
                # Write to output topic
                result_df.selectExpr(
                    "city AS key",
                    "to_json(struct(*)) AS value"
                ).write \
                    .format("kafka") \
                    .option("kafka.bootstrap.servers", self.kafka_servers) \
                    .option("topic", self.output_topic) \
                    .save()
                
                logger.info(f"✓ Batch {batch_id} processed and sent to {self.output_topic}")
            
            else:
                logger.warning("Fuzzy logic unavailable, skipping severity assessment")
        
        except Exception as e:
            logger.error(f"Error processing batch {batch_id}: {e}", exc_info=True)
    
    def start_streaming(self):
        """Start Spark Streaming from Kafka."""
        logger.info("🚀 Starting Spark Streaming consumer...")
        logger.info(f"   Input: {self.input_topic} @ {self.kafka_servers}")
        logger.info(f"   Output: {self.output_topic}")
        
        # Define schema for incoming data
        schema = StructType([
            StructField("city", StringType(), True),
            StructField("latitude", DoubleType(), True),
            StructField("longitude", DoubleType(), True),
            StructField("timestamp", StringType(), True),
            StructField("temperature", DoubleType(), True),
            StructField("precipitation", DoubleType(), True),
            StructField("wind_speed", DoubleType(), True),
            StructField("pressure", DoubleType(), True),
            StructField("humidity", DoubleType(), True),
            StructField("ingested_at", StringType(), True),
            StructField("source", StringType(), True)
        ])
        
        # Read from Kafka
        df = self.spark \
            .readStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", self.kafka_servers) \
            .option("subscribe", self.input_topic) \
            .option("startingOffsets", "latest") \
            .option("maxOffsetsPerTrigger", 100) \
            .load()
        
        # Parse JSON data
        weather_df = df.select(
            col("key").cast("string").alias("city_key"),
            from_json(col("value").cast("string"), schema).alias("data"),
            col("timestamp").alias("kafka_timestamp")
        ).select("city_key", "data.*", "kafka_timestamp")
        
        logger.info("✓ Kafka stream configured")
        
        # Write stream with foreachBatch
        query = weather_df \
            .writeStream \
            .foreachBatch(self.process_batch) \
            .outputMode("update") \
            .trigger(processingTime='10 seconds') \
            .start()
        
        logger.info("✓ Stream processing started")
        logger.info("⏳ Waiting for data...")
        
        # Wait for termination
        query.awaitTermination()
    
    def stop(self):
        """Stop Spark session."""
        if self.spark:
            logger.info("Stopping Spark session...")
            self.spark.stop()
            logger.info("✓ Spark stopped")


def main():
    """Main entry point for Spark Streaming consumer."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Spark Streaming Weather Consumer')
    parser.add_argument(
        '--kafka-servers',
        default='localhost:9093',
        help='Kafka bootstrap servers (default: localhost:9093)'
    )
    parser.add_argument(
        '--input-topic',
        default='weather-raw-data',
        help='Input Kafka topic (default: weather-raw-data)'
    )
    parser.add_argument(
        '--output-topic',
        default='weather-predictions',
        help='Output Kafka topic (default: weather-predictions)'
    )
    
    args = parser.parse_args()
    
    # Initialize processor
    processor = WeatherStreamProcessor(
        kafka_servers=args.kafka_servers,
        input_topic=args.input_topic,
        output_topic=args.output_topic
    )
    
    try:
        # Start streaming
        processor.start_streaming()
    except KeyboardInterrupt:
        logger.info("\n⏹️  Stopping consumer (KeyboardInterrupt)...")
    finally:
        processor.stop()


if __name__ == '__main__':
    main()
