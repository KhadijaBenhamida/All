"""
Knowledge Graph Module using Neo4j.

Provides graph-based knowledge representation for analyzing weather patterns,
event relationships, and historical correlations.
"""

from datetime import datetime, timedelta
try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False
    print("Warning: neo4j driver not installed. Knowledge graph features disabled.")
    print("Install with: pip install neo4j")


class WeatherKnowledgeGraph:
    """Weather knowledge graph using Neo4j for relationship-based analysis."""
    
    def __init__(self, uri="bolt://localhost:7687", user="neo4j", password="password"):
        if not NEO4J_AVAILABLE:
            raise ImportError("neo4j driver is required. Install with: pip install neo4j")
        
        try:
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            print(f"✓ Connected to Neo4j at {uri}")
        except Exception as e:
            print(f"⚠️  Neo4j connection failed: {e}")
            print("  Make sure Neo4j is running: docker run -p 7687:7687 -p 7474:7474 neo4j")
            self.driver = None
    
    def close(self):
        """Close Neo4j driver connection."""
        if self.driver:
            self.driver.close()
    
    def create_schema(self):
        """Create graph schema with constraints and indexes."""
        if not self.driver:
            return
        
        with self.driver.session() as session:
            # Create constraints
            try:
                session.run("""
                    CREATE CONSTRAINT city_name IF NOT EXISTS
                    FOR (c:City) REQUIRE c.name IS UNIQUE
                """)
            except:
                pass
            
            try:
                session.run("""
                    CREATE CONSTRAINT forecast_id IF NOT EXISTS
                    FOR (f:Forecast) REQUIRE f.id IS UNIQUE
                """)
            except:
                pass
            
            # Create indexes
            try:
                session.run("""
                    CREATE INDEX event_type IF NOT EXISTS
                    FOR (e:Event) ON (e.type)
                """)
            except:
                pass
            
            try:
                session.run("""
                    CREATE INDEX forecast_date IF NOT EXISTS
                    FOR (f:Forecast) ON (f.date)
                """)
            except:
                pass
            
            print("✓ Schema created/verified")
    
    def add_city(self, name, latitude, longitude):
        """
        Add city node to graph.
        
        Args:
            name (str): City name
            latitude (float): Latitude coordinate
            longitude (float): Longitude coordinate
            
        Returns:
            dict: City node properties
        """
        if not self.driver:
            return None
        
        with self.driver.session() as session:
            result = session.run("""
                MERGE (c:City {name: $name})
                SET c.latitude = $latitude,
                    c.longitude = $longitude,
                    c.updated_at = datetime()
                RETURN c
            """, name=name, latitude=latitude, longitude=longitude)
            record = result.single()
            return dict(record['c']) if record else None
    
    def add_forecast(self, city_name, forecast_date, forecast_data):
        """
        Add forecast node and link to city.
        
        Args:
            city_name (str): City name
            forecast_date (str): Forecast date (YYYY-MM-DD)
            forecast_data (dict): Forecast measurements
            
        Returns:
            dict: Forecast node properties
        """
        if not self.driver:
            return None
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})
                CREATE (f:Forecast {
                    id: randomUUID(),
                    date: date($forecast_date),
                    temperature_max: $temp_max,
                    temperature_min: $temp_min,
                    temperature_mean: $temp_mean,
                    precipitation: $precipitation,
                    wind_speed: $wind_speed,
                    pressure: $pressure,
                    humidity: $humidity,
                    created_at: datetime()
                })
                CREATE (c)-[:HAS_FORECAST]->(f)
                RETURN f.id as id
            """, 
                city_name=city_name,
                forecast_date=forecast_date,
                temp_max=forecast_data.get('max_temperature', 0),
                temp_min=forecast_data.get('min_temperature', 0),
                temp_mean=forecast_data.get('mean_temperature', 0),
                precipitation=forecast_data.get('total_precipitation', 0),
                wind_speed=forecast_data.get('mean_windSpeed', 0),
                pressure=forecast_data.get('mean_pressure', 0),
                humidity=forecast_data.get('mean_humidity', 0)
            )
            record = result.single()
            return record['id'] if record else None
    
    def add_event(self, forecast_id, event_type, severity, confidence, details=None):
        """
        Add extreme event node and link to forecast.
        
        Args:
            forecast_id (str): UUID of forecast node
            event_type (str): Event type (heat_wave, flood, etc.)
            severity (str): Severity level (LOW, MODERATE, HIGH, EXTREME)
            confidence (float): Prediction confidence (0-1)
            details (dict, optional): Additional event details
            
        Returns:
            dict: Event node properties
        """
        if not self.driver:
            return None
        
        with self.driver.session() as session:
            details = details or {}
            result = session.run("""
                MATCH (f:Forecast {id: $forecast_id})
                CREATE (e:Event {
                    id: randomUUID(),
                    type: $event_type,
                    severity: $severity,
                    confidence: $confidence,
                    duration: $duration,
                    description: $description,
                    detected_at: datetime()
                })
                CREATE (f)-[:HAS_EVENT]->(e)
                RETURN e.id as id
            """, 
                forecast_id=forecast_id,
                event_type=event_type,
                severity=severity,
                confidence=confidence,
                duration=details.get('duration', 1),
                description=details.get('description', '')
            )
            record = result.single()
            return record['id'] if record else None
    
    def find_similar_events(self, event_type, city_name, days_back=30, limit=10):
        """
        Find similar historical events.
        
        Args:
            event_type (str): Event type to search for
            city_name (str): City name
            days_back (int): Number of days to look back
            limit (int): Maximum results to return
            
        Returns:
            list: Similar event records
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})-[:HAS_FORECAST]->(f:Forecast)-[:HAS_EVENT]->(e:Event)
                WHERE e.type = $event_type
                  AND f.date >= date() - duration({days: $days_back})
                WITH e, f
                ORDER BY f.date DESC
                LIMIT $limit
                RETURN e.type as type, 
                       e.severity as severity, 
                       e.confidence as confidence, 
                       f.date as date,
                       f.temperature_max as temp_max, 
                       f.precipitation as precipitation,
                       f.wind_speed as wind_speed
            """, 
                city_name=city_name,
                event_type=event_type,
                days_back=days_back,
                limit=limit
            )
            return [dict(record) for record in result]
    
    def get_event_patterns(self, city_name):
        """
        Analyze event patterns for a city.
        
        Args:
            city_name (str): City name
            
        Returns:
            list: Event pattern statistics
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})-[:HAS_FORECAST]->(f:Forecast)-[:HAS_EVENT]->(e:Event)
                WITH e.type AS event_type, 
                     COUNT(*) AS frequency,
                     AVG(f.temperature_max) AS avg_temp,
                     AVG(f.precipitation) AS avg_precip,
                     AVG(f.wind_speed) AS avg_wind,
                     AVG(e.confidence) AS avg_confidence
                RETURN event_type, frequency, 
                       avg_temp, avg_precip, avg_wind, avg_confidence
                ORDER BY frequency DESC
            """, city_name=city_name)
            return [dict(record) for record in result]
    
    def get_event_correlations(self, min_occurrences=5):
        """
        Find correlations between different event types.
        
        Args:
            min_occurrences (int): Minimum co-occurrences to report
            
        Returns:
            list: Event correlation records
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (f:Forecast)-[:HAS_EVENT]->(e1:Event)
                MATCH (f)-[:HAS_EVENT]->(e2:Event)
                WHERE e1.type < e2.type
                WITH e1.type AS event1, e2.type AS event2, COUNT(*) AS co_occurrence
                WHERE co_occurrence >= $min_occurrences
                RETURN event1, event2, co_occurrence
                ORDER BY co_occurrence DESC
            """, min_occurrences=min_occurrences)
            return [dict(record) for record in result]
    
    def get_seasonal_patterns(self, city_name, event_type):
        """
        Analyze seasonal patterns for specific event type.
        
        Args:
            city_name (str): City name
            event_type (str): Event type
            
        Returns:
            list: Monthly distribution of events
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})-[:HAS_FORECAST]->(f:Forecast)-[:HAS_EVENT]->(e:Event)
                WHERE e.type = $event_type
                WITH f.date.month AS month, COUNT(*) AS occurrences
                RETURN month, occurrences
                ORDER BY month
            """, city_name=city_name, event_type=event_type)
            return [dict(record) for record in result]
    
    def get_event_sequences(self, city_name, days_window=7):
        """
        Find event sequences (what typically follows what).
        
        Args:
            city_name (str): City name
            days_window (int): Days between events to consider them sequential
            
        Returns:
            list: Event sequence patterns
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})-[:HAS_FORECAST]->(f1:Forecast)-[:HAS_EVENT]->(e1:Event)
                MATCH (c)-[:HAS_FORECAST]->(f2:Forecast)-[:HAS_EVENT]->(e2:Event)
                WHERE f2.date > f1.date 
                  AND f2.date <= f1.date + duration({days: $days_window})
                  AND e1.type <> e2.type
                WITH e1.type AS first_event, e2.type AS second_event, COUNT(*) AS frequency
                WHERE frequency > 2
                RETURN first_event, second_event, frequency
                ORDER BY frequency DESC
            """, city_name=city_name, days_window=days_window)
            return [dict(record) for record in result]
    
    def get_extreme_forecast_days(self, city_name, threshold_temp=35, threshold_precip=50):
        """
        Get days with extreme weather conditions.
        
        Args:
            city_name (str): City name
            threshold_temp (float): Temperature threshold (°C)
            threshold_precip (float): Precipitation threshold (mm)
            
        Returns:
            list: Extreme weather days
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})-[:HAS_FORECAST]->(f:Forecast)
                WHERE f.temperature_max >= $threshold_temp 
                   OR f.precipitation >= $threshold_precip
                OPTIONAL MATCH (f)-[:HAS_EVENT]->(e:Event)
                RETURN f.date as date,
                       f.temperature_max as temp_max,
                       f.precipitation as precipitation,
                       f.wind_speed as wind_speed,
                       COLLECT(e.type) as events
                ORDER BY f.date DESC
                LIMIT 20
            """, 
                city_name=city_name,
                threshold_temp=threshold_temp,
                threshold_precip=threshold_precip
            )
            return [dict(record) for record in result]
    
    def clear_old_data(self, days_to_keep=90):
        """
        Delete old forecast and event data.
        
        Args:
            days_to_keep (int): Number of days of data to retain
            
        Returns:
            dict: Deletion statistics
        """
        if not self.driver:
            return {}
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (f:Forecast)
                WHERE f.date < date() - duration({days: $days_to_keep})
                OPTIONAL MATCH (f)-[:HAS_EVENT]->(e:Event)
                WITH f, e, COUNT(e) as event_count
                DETACH DELETE f, e
                RETURN COUNT(DISTINCT f) as forecasts_deleted, 
                       SUM(event_count) as events_deleted
            """, days_to_keep=days_to_keep)
            record = result.single()
            return dict(record) if record else {}
    
    def get_graph_stats(self):
        """Get statistics about knowledge graph content."""
        if not self.driver:
            return {}
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City) 
                OPTIONAL MATCH (c)-[:HAS_FORECAST]->(f:Forecast)
                OPTIONAL MATCH (f)-[:HAS_EVENT]->(e:Event)
                RETURN COUNT(DISTINCT c) as cities,
                       COUNT(DISTINCT f) as forecasts,
                       COUNT(DISTINCT e) as events
            """)
            record = result.single()
            return dict(record) if record else {}


# Fallback class when Neo4j is not available
class MockKnowledgeGraph:
    """Mock knowledge graph for when Neo4j is unavailable."""
    
    def __init__(self, *args, **kwargs):
        print("⚠️  Using mock knowledge graph (Neo4j not available)")
        self.data = {'cities': {}, 'forecasts': [], 'events': []}
    
    def close(self):
        pass
    
    def create_schema(self):
        pass
    
    def add_city(self, name, latitude, longitude):
        self.data['cities'][name] = {'name': name, 'latitude': latitude, 'longitude': longitude}
        return self.data['cities'][name]
    
    def add_forecast(self, city_name, forecast_date, forecast_data):
        forecast_id = f"mock_{len(self.data['forecasts'])}"
        self.data['forecasts'].append({
            'id': forecast_id,
            'city': city_name,
            'date': forecast_date,
            **forecast_data
        })
        return forecast_id
    
    def add_event(self, forecast_id, event_type, severity, confidence, details=None):
        event_id = f"mock_event_{len(self.data['events'])}"
        self.data['events'].append({
            'id': event_id,
            'forecast_id': forecast_id,
            'type': event_type,
            'severity': severity,
            'confidence': confidence
        })
        return event_id
    
    def find_similar_events(self, *args, **kwargs):
        return []
    
    def get_event_patterns(self, *args, **kwargs):
        return []
    
    def get_event_correlations(self, *args, **kwargs):
        return []
    
    def get_graph_stats(self):
        return {
            'cities': len(self.data['cities']),
            'forecasts': len(self.data['forecasts']),
            'events': len(self.data['events'])
        }


if __name__ == '__main__':
    # Example usage and testing
    if NEO4J_AVAILABLE:
        print("🧠 Testing Knowledge Graph\n")
        
        try:
            kg = WeatherKnowledgeGraph()
            
            # Create schema
            kg.create_schema()
            
            # Add cities
            print("Adding cities...")
            kg.add_city("Casablanca", 33.5731, -7.5898)
            kg.add_city("BeniMellal", 32.3372, -6.3498)
            kg.add_city("Sale", 34.0531, -6.7985)
            
            # Add forecast
            print("Adding forecast...")
            forecast_id = kg.add_forecast(
                city_name="Casablanca",
                forecast_date="2026-01-05",
                forecast_data={
                    'max_temperature': 42.5,
                    'min_temperature': 28.0,
                    'mean_temperature': 35.0,
                    'total_precipitation': 0.0,
                    'mean_windSpeed': 8.5,
                    'mean_pressure': 1013.0,
                    'mean_humidity': 65.0
                }
            )
            print(f"  Forecast ID: {forecast_id}")
            
            # Add event
            if forecast_id:
                print("Adding event...")
                event_id = kg.add_event(
                    forecast_id=forecast_id,
                    event_type="heat_wave",
                    severity="HIGH",
                    confidence=0.95,
                    details={'duration': 3, 'description': 'Severe heat wave expected'}
                )
                print(f"  Event ID: {event_id}\n")
            
            # Get statistics
            stats = kg.get_graph_stats()
            print(f"Knowledge Graph Statistics:")
            print(f"  Cities: {stats.get('cities', 0)}")
            print(f"  Forecasts: {stats.get('forecasts', 0)}")
            print(f"  Events: {stats.get('events', 0)}")
            
            kg.close()
        
        except Exception as e:
            print(f"❌ Error: {e}")
            print("  Make sure Neo4j is running on bolt://localhost:7687")
    else:
        print("❌ neo4j driver not available. Install with: pip install neo4j")
        print("  Also start Neo4j: docker run -p 7687:7687 -p 7474:7474 neo4j")
