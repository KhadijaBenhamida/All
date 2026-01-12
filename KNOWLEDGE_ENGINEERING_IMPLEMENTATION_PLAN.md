# 🧠 Knowledge Engineering Module - Implementation Plan

## Overview
Advanced knowledge representation system for weather forecasting using fuzzy logic, ontologies, and knowledge graphs.

---

## 1. FUZZY LOGIC SYSTEM (Week 1)

### 1.1 Install Dependencies
```bash
pip install scikit-fuzzy numpy
```

### 1.2 Create Fuzzy Logic Module

```python
# model/knowledge_engineering/fuzzy_logic.py
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class WeatherFuzzySystem:
    """Fuzzy logic system for weather severity classification."""
    
    def __init__(self):
        # Define fuzzy variables
        self.temperature = ctrl.Antecedent(np.arange(-10, 51, 1), 'temperature')
        self.wind_speed = ctrl.Antecedent(np.arange(0, 41, 1), 'wind_speed')
        self.precipitation = ctrl.Antecedent(np.arange(0, 201, 1), 'precipitation')
        self.severity = ctrl.Consequent(np.arange(0, 101, 1), 'severity')
        
        # Define membership functions
        self._define_temperature_membership()
        self._define_wind_membership()
        self._define_precipitation_membership()
        self._define_severity_membership()
        
        # Define rules
        self._define_fuzzy_rules()
        
        # Create control system
        self.control_system = ctrl.ControlSystem(self.rules)
        self.simulator = ctrl.ControlSystemSimulation(self.control_system)
    
    def _define_temperature_membership(self):
        """Define temperature fuzzy sets."""
        self.temperature['very_cold'] = fuzz.trimf(self.temperature.universe, [-10, -10, 5])
        self.temperature['cold'] = fuzz.trimf(self.temperature.universe, [0, 10, 20])
        self.temperature['moderate'] = fuzz.trimf(self.temperature.universe, [15, 22, 30])
        self.temperature['hot'] = fuzz.trimf(self.temperature.universe, [25, 35, 40])
        self.temperature['very_hot'] = fuzz.trimf(self.temperature.universe, [35, 50, 50])
    
    def _define_wind_membership(self):
        """Define wind speed fuzzy sets."""
        self.wind_speed['calm'] = fuzz.trimf(self.wind_speed.universe, [0, 0, 5])
        self.wind_speed['light'] = fuzz.trimf(self.wind_speed.universe, [3, 8, 12])
        self.wind_speed['moderate'] = fuzz.trimf(self.wind_speed.universe, [10, 15, 20])
        self.wind_speed['strong'] = fuzz.trimf(self.wind_speed.universe, [18, 25, 30])
        self.wind_speed['very_strong'] = fuzz.trimf(self.wind_speed.universe, [28, 40, 40])
    
    def _define_precipitation_membership(self):
        """Define precipitation fuzzy sets."""
        self.precipitation['none'] = fuzz.trimf(self.precipitation.universe, [0, 0, 1])
        self.precipitation['light'] = fuzz.trimf(self.precipitation.universe, [0, 5, 15])
        self.precipitation['moderate'] = fuzz.trimf(self.precipitation.universe, [10, 25, 50])
        self.precipitation['heavy'] = fuzz.trimf(self.precipitation.universe, [40, 75, 120])
        self.precipitation['extreme'] = fuzz.trimf(self.precipitation.universe, [100, 200, 200])
    
    def _define_severity_membership(self):
        """Define severity output fuzzy sets."""
        self.severity['minimal'] = fuzz.trimf(self.severity.universe, [0, 0, 25])
        self.severity['low'] = fuzz.trimf(self.severity.universe, [15, 35, 50])
        self.severity['moderate'] = fuzz.trimf(self.severity.universe, [40, 55, 70])
        self.severity['high'] = fuzz.trimf(self.severity.universe, [60, 75, 85])
        self.severity['extreme'] = fuzz.trimf(self.severity.universe, [80, 100, 100])
    
    def _define_fuzzy_rules(self):
        """Define fuzzy inference rules."""
        self.rules = [
            # Extreme heat rules
            ctrl.Rule(self.temperature['very_hot'] & self.wind_speed['calm'], 
                     self.severity['extreme']),
            ctrl.Rule(self.temperature['very_hot'] & self.wind_speed['light'], 
                     self.severity['high']),
            
            # Cold weather rules
            ctrl.Rule(self.temperature['very_cold'] & self.wind_speed['strong'], 
                     self.severity['extreme']),
            ctrl.Rule(self.temperature['cold'] & self.wind_speed['very_strong'], 
                     self.severity['high']),
            
            # Heavy rain rules
            ctrl.Rule(self.precipitation['extreme'] & self.wind_speed['strong'], 
                     self.severity['extreme']),
            ctrl.Rule(self.precipitation['heavy'] & self.wind_speed['moderate'], 
                     self.severity['high']),
            
            # Moderate conditions
            ctrl.Rule(self.temperature['moderate'] & self.wind_speed['light'] & 
                     self.precipitation['none'], 
                     self.severity['minimal']),
        ]
    
    def evaluate_weather_severity(self, temperature, wind_speed, precipitation):
        """Evaluate weather severity using fuzzy logic.
        
        Args:
            temperature (float): Temperature in °C
            wind_speed (float): Wind speed in m/s
            precipitation (float): Precipitation in mm
            
        Returns:
            dict: {
                'severity_score': float (0-100),
                'severity_label': str,
                'linguistic_description': str
            }
        """
        # Set inputs
        self.simulator.input['temperature'] = temperature
        self.simulator.input['wind_speed'] = wind_speed
        self.simulator.input['precipitation'] = precipitation
        
        # Compute output
        self.simulator.compute()
        severity_score = self.simulator.output['severity']
        
        # Determine linguistic label
        if severity_score < 25:
            label = "MINIMAL"
            description = "Weather conditions are safe and comfortable"
        elif severity_score < 50:
            label = "LOW"
            description = "Minor weather inconveniences possible"
        elif severity_score < 70:
            label = "MODERATE"
            description = "Moderate weather conditions, take precautions"
        elif severity_score < 85:
            label = "HIGH"
            description = "Severe weather conditions, avoid outdoor activities"
        else:
            label = "EXTREME"
            description = "Dangerous weather conditions, stay indoors"
        
        return {
            'severity_score': round(severity_score, 2),
            'severity_label': label,
            'linguistic_description': description
        }

# Example usage
if __name__ == '__main__':
    fuzzy_system = WeatherFuzzySystem()
    
    # Test case 1: Extreme heat
    result = fuzzy_system.evaluate_weather_severity(
        temperature=45,
        wind_speed=3,
        precipitation=0
    )
    print(f"Extreme heat: {result}")
    
    # Test case 2: Heavy rain with wind
    result = fuzzy_system.evaluate_weather_severity(
        temperature=20,
        wind_speed=18,
        precipitation=120
    )
    print(f"Storm: {result}")
```

---

## 2. WEATHER ONTOLOGY (Week 2)

### 2.1 Install Dependencies
```bash
pip install owlready2 rdflib
```

### 2.2 Create Weather Ontology

```python
# model/knowledge_engineering/ontology.py
from owlready2 import *
import os

class WeatherOntology:
    """Weather domain ontology using OWL."""
    
    def __init__(self, ontology_path="weather_ontology.owl"):
        self.ontology_path = ontology_path
        
        # Create or load ontology
        if os.path.exists(ontology_path):
            self.onto = get_ontology(f"file://{ontology_path}").load()
        else:
            self.onto = get_ontology("http://weather.kulxi.ma/ontology.owl")
            self._create_classes()
            self._create_properties()
            self._create_individuals()
            self.onto.save(file=ontology_path)
    
    def _create_classes(self):
        """Define ontology classes."""
        with self.onto:
            # Main classes
            class WeatherPhenomenon(Thing): pass
            class Location(Thing): pass
            class TemporalEntity(Thing): pass
            class Measurement(Thing): pass
            class EventType(Thing): pass
            
            # Weather phenomenon subclasses
            class Temperature(WeatherPhenomenon): pass
            class Precipitation(WeatherPhenomenon): pass
            class Wind(WeatherPhenomenon): pass
            class AtmosphericPressure(WeatherPhenomenon): pass
            class Visibility(WeatherPhenomenon): pass
            
            # Temperature subclasses
            class ExtremeHeat(Temperature): pass
            class ExtremeCold(Temperature): pass
            class MildTemperature(Temperature): pass
            
            # Precipitation subclasses
            class Rain(Precipitation): pass
            class Snow(Precipitation): pass
            class Hail(Precipitation): pass
            class Drought(Precipitation): pass
            
            # Rain intensity
            class LightRain(Rain): pass
            class ModerateRain(Rain): pass
            class HeavyRain(Rain): pass
            class ExtremePrecipitation(Rain): pass
            
            # Wind categories
            class Calm(Wind): pass
            class LightWind(Wind): pass
            class ModerateWind(Wind): pass
            class StrongWind(Wind): pass
            class Storm(Wind): pass
            
            # Extreme events
            class HeatWave(ExtremeHeat, EventType): pass
            class ColdSpell(ExtremeCold, EventType): pass
            class Flood(ExtremePrecipitation, EventType): pass
            class WindStorm(Storm, EventType): pass
    
    def _create_properties(self):
        """Define ontology properties."""
        with self.onto:
            # Object properties (relationships)
            class hasWeatherPhenomenon(ObjectProperty):
                domain = [Location]
                range = [WeatherPhenomenon]
            
            class occursDuring(ObjectProperty):
                domain = [WeatherPhenomenon]
                range = [TemporalEntity]
            
            class hasSeverity(ObjectProperty):
                domain = [EventType]
            
            class affectsLocation(ObjectProperty):
                domain = [EventType]
                range = [Location]
            
            class causes(ObjectProperty):
                domain = [WeatherPhenomenon]
                range = [EventType]
            
            # Data properties (attributes)
            class hasValue(DataProperty):
                domain = [Measurement]
                range = [float]
            
            class hasUnit(DataProperty):
                domain = [Measurement]
                range = [str]
            
            class hasThreshold(DataProperty):
                domain = [EventType]
                range = [float]
            
            class hasDuration(DataProperty):
                domain = [EventType]
                range = [int]
            
            class hasConfidence(DataProperty):
                domain = [EventType]
                range = [float]
    
    def _create_individuals(self):
        """Create ontology individuals (instances)."""
        with self.onto:
            # Moroccan cities
            casablanca = Location("Casablanca")
            beni_mellal = Location("BeniMellal")
            sale = Location("Sale")
            
            # Event type instances
            heat_wave_event = HeatWave("HeatWaveEvent")
            heat_wave_event.hasThreshold = [40.0]
            heat_wave_event.hasDuration = [3]
            
            cold_spell_event = ColdSpell("ColdSpellEvent")
            cold_spell_event.hasThreshold = [5.0]
            cold_spell_event.hasDuration = [3]
            
            flood_event = Flood("FloodEvent")
            flood_event.hasThreshold = [100.0]
    
    def query_extreme_events(self, min_severity="HIGH"):
        """Query extreme weather events."""
        query = f"""
        SELECT ?event ?threshold ?duration
        WHERE {{
            ?event rdf:type :EventType .
            ?event :hasThreshold ?threshold .
            ?event :hasDuration ?duration .
            FILTER (?threshold > 30)
        }}
        """
        results = list(default_world.sparql(query))
        return results
    
    def add_forecast_event(self, event_type, location, value, confidence):
        """Add new forecast event to ontology."""
        with self.onto:
            event_name = f"{event_type}_{location}_{datetime.now().strftime('%Y%m%d')}"
            
            if event_type == "heat_wave":
                event = HeatWave(event_name)
            elif event_type == "cold_spell":
                event = ColdSpell(event_name)
            elif event_type == "flood":
                event = Flood(event_name)
            else:
                event = EventType(event_name)
            
            # Set properties
            event.hasConfidence = [confidence]
            
            # Link to location
            location_obj = self.onto.search_one(iri=f"*{location}")
            if location_obj:
                event.affectsLocation = [location_obj]
        
        self.onto.save(file=self.ontology_path)
        return event

# Example usage
if __name__ == '__main__':
    ontology = WeatherOntology()
    
    # Add forecast event
    event = ontology.add_forecast_event(
        event_type="heat_wave",
        location="Casablanca",
        value=42.5,
        confidence=0.95
    )
    print(f"Created event: {event}")
    
    # Query events
    results = ontology.query_extreme_events()
    print(f"Extreme events: {results}")
```

---

## 3. KNOWLEDGE GRAPH (Week 2-3)

### 3.1 Install Neo4j & Driver
```bash
pip install neo4j py2neo
# Download Neo4j Desktop from neo4j.com
```

### 3.2 Create Knowledge Graph Module

```python
# model/knowledge_engineering/knowledge_graph.py
from neo4j import GraphDatabase
from datetime import datetime

class WeatherKnowledgeGraph:
    """Weather knowledge graph using Neo4j."""
    
    def __init__(self, uri="bolt://localhost:7687", user="neo4j", password="password"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        self.driver.close()
    
    def create_schema(self):
        """Create graph schema with constraints and indexes."""
        with self.driver.session() as session:
            # Create constraints
            session.run("""
                CREATE CONSTRAINT city_name IF NOT EXISTS
                FOR (c:City) REQUIRE c.name IS UNIQUE
            """)
            
            session.run("""
                CREATE CONSTRAINT forecast_id IF NOT EXISTS
                FOR (f:Forecast) REQUIRE f.id IS UNIQUE
            """)
            
            # Create indexes
            session.run("""
                CREATE INDEX event_type IF NOT EXISTS
                FOR (e:Event) ON (e.type)
            """)
            
            session.run("""
                CREATE INDEX forecast_date IF NOT EXISTS
                FOR (f:Forecast) ON (f.date)
            """)
    
    def add_city(self, name, latitude, longitude):
        """Add city node to graph."""
        with self.driver.session() as session:
            result = session.run("""
                MERGE (c:City {name: $name})
                SET c.latitude = $latitude,
                    c.longitude = $longitude
                RETURN c
            """, name=name, latitude=latitude, longitude=longitude)
            return result.single()
    
    def add_forecast(self, city_name, forecast_date, forecast_data):
        """Add forecast node and link to city."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})
                CREATE (f:Forecast {
                    id: randomUUID(),
                    date: date($forecast_date),
                    temperature_max: $temp_max,
                    temperature_min: $temp_min,
                    precipitation: $precipitation,
                    wind_speed: $wind_speed,
                    created_at: datetime()
                })
                CREATE (c)-[:HAS_FORECAST]->(f)
                RETURN f
            """, 
                city_name=city_name,
                forecast_date=forecast_date,
                temp_max=forecast_data['max_temperature'],
                temp_min=forecast_data['min_temperature'],
                precipitation=forecast_data['total_precipitation'],
                wind_speed=forecast_data['mean_windSpeed']
            )
            return result.single()
    
    def add_event(self, forecast_id, event_type, severity, confidence):
        """Add extreme event node and link to forecast."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (f:Forecast {id: $forecast_id})
                CREATE (e:Event {
                    id: randomUUID(),
                    type: $event_type,
                    severity: $severity,
                    confidence: $confidence,
                    detected_at: datetime()
                })
                CREATE (f)-[:HAS_EVENT]->(e)
                RETURN e
            """, 
                forecast_id=forecast_id,
                event_type=event_type,
                severity=severity,
                confidence=confidence
            )
            return result.single()
    
    def find_similar_events(self, event_type, city_name, days_back=30):
        """Find similar historical events."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})-[:HAS_FORECAST]->(f:Forecast)-[:HAS_EVENT]->(e:Event)
                WHERE e.type = $event_type
                  AND f.date >= date() - duration({days: $days_back})
                RETURN e.type, e.severity, e.confidence, f.date, 
                       f.temperature_max, f.precipitation
                ORDER BY f.date DESC
                LIMIT 10
            """, 
                city_name=city_name,
                event_type=event_type,
                days_back=days_back
            )
            return [record.data() for record in result]
    
    def get_event_patterns(self, city_name):
        """Analyze event patterns for a city."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:City {name: $city_name})-[:HAS_FORECAST]->(f:Forecast)-[:HAS_EVENT]->(e:Event)
                WITH e.type AS event_type, 
                     COUNT(*) AS frequency,
                     AVG(f.temperature_max) AS avg_temp,
                     AVG(f.precipitation) AS avg_precip
                RETURN event_type, frequency, avg_temp, avg_precip
                ORDER BY frequency DESC
            """, city_name=city_name)
            return [record.data() for record in result]
    
    def get_event_correlations(self):
        """Find correlations between different event types."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (f:Forecast)-[:HAS_EVENT]->(e1:Event)
                MATCH (f)-[:HAS_EVENT]->(e2:Event)
                WHERE e1.type <> e2.type
                WITH e1.type AS event1, e2.type AS event2, COUNT(*) AS co_occurrence
                WHERE co_occurrence > 5
                RETURN event1, event2, co_occurrence
                ORDER BY co_occurrence DESC
            """)
            return [record.data() for record in result]

# Example usage
if __name__ == '__main__':
    kg = WeatherKnowledgeGraph()
    
    # Create schema
    kg.create_schema()
    
    # Add cities
    kg.add_city("Casablanca", 33.5731, -7.5898)
    kg.add_city("BeniMellal", 32.3372, -6.3498)
    
    # Add forecast
    forecast = kg.add_forecast(
        city_name="Casablanca",
        forecast_date="2026-01-05",
        forecast_data={
            'max_temperature': 42.5,
            'min_temperature': 28.0,
            'total_precipitation': 0.0,
            'mean_windSpeed': 8.5
        }
    )
    
    # Add event
    kg.add_event(
        forecast_id=forecast['f']['id'],
        event_type="heat_wave",
        severity="HIGH",
        confidence=0.95
    )
    
    # Query patterns
    patterns = kg.get_event_patterns("Casablanca")
    print(f"Event patterns: {patterns}")
    
    kg.close()
```

---

## 4. INTEGRATION WITH EXISTING SYSTEM

### 4.1 Update API with Knowledge Engineering

```python
# model/api.py - Add new endpoints

from model.knowledge_engineering.fuzzy_logic import WeatherFuzzySystem
from model.knowledge_engineering.ontology import WeatherOntology
from model.knowledge_engineering.knowledge_graph import WeatherKnowledgeGraph

# Initialize systems
fuzzy_system = WeatherFuzzySystem()
ontology = WeatherOntology()
kg = WeatherKnowledgeGraph()

@app.post("/forecast/advanced")
def forecast_with_knowledge_engineering(req: ForecastRequest, db: Session = Depends(get_db)):
    """Generate forecast with fuzzy logic and knowledge graph integration."""
    # Generate base forecast
    result = run_forecast(str(artifact_path))
    
    # Enhance with fuzzy logic
    for day in result["forecast"]:
        fuzzy_result = fuzzy_system.evaluate_weather_severity(
            temperature=day["max_temperature"],
            wind_speed=day["mean_windSpeed"],
            precipitation=day["total_precipitation"]
        )
        day["fuzzy_severity"] = fuzzy_result
    
    # Add to knowledge graph
    forecast_node = kg.add_forecast(
        city_name=req.city_name,
        forecast_date=result["metadata"]["forecast_period"]["start"],
        forecast_data=result["forecast"][0]
    )
    
    # Query similar historical events
    if "events" in result:
        for event in result["events"]["detailed_events"]:
            similar_events = kg.find_similar_events(
                event_type=event["type"],
                city_name=req.city_name
            )
            event["historical_occurrences"] = len(similar_events)
            event["similar_events"] = similar_events[:3]
    
    return result

@app.get("/knowledge/patterns/{city_name}")
def get_weather_patterns(city_name: str):
    """Get weather pattern analysis from knowledge graph."""
    patterns = kg.get_event_patterns(city_name)
    correlations = kg.get_event_correlations()
    
    return {
        "city": city_name,
        "event_patterns": patterns,
        "event_correlations": correlations
    }
```

---

## 5. REQUIREMENTS UPDATE

```txt
# requirements.txt - Add these dependencies

# Knowledge Engineering
scikit-fuzzy==0.4.2
owlready2==0.42
rdflib==7.0.0
neo4j==5.15.0
py2neo==2021.2.3
```

---

## 6. TESTING

```python
# tests/test_knowledge_engineering.py
import pytest
from model.knowledge_engineering.fuzzy_logic import WeatherFuzzySystem
from model.knowledge_engineering.ontology import WeatherOntology
from model.knowledge_engineering.knowledge_graph import WeatherKnowledgeGraph

def test_fuzzy_logic_extreme_heat():
    fuzzy = WeatherFuzzySystem()
    result = fuzzy.evaluate_weather_severity(45, 3, 0)
    assert result['severity_label'] in ['HIGH', 'EXTREME']
    assert result['severity_score'] > 70

def test_ontology_creation():
    onto = WeatherOntology()
    event = onto.add_forecast_event("heat_wave", "Casablanca", 42.5, 0.95)
    assert event is not None

def test_knowledge_graph_query():
    kg = WeatherKnowledgeGraph()
    patterns = kg.get_event_patterns("Casablanca")
    assert isinstance(patterns, list)
    kg.close()
```

---

## ESTIMATED TIMELINE

- **Week 1**: Fuzzy Logic System (2-3 days)
- **Week 2**: Weather Ontology (3-4 days)  
- **Week 3**: Knowledge Graph (4-5 days)
- **Week 3**: Integration & Testing (2-3 days)

**Total: 2-3 weeks** for complete knowledge engineering module

---

## BENEFITS

1. **Fuzzy Logic**: Better severity classification with linguistic variables
2. **Ontology**: Semantic relationships between weather concepts
3. **Knowledge Graph**: Historical pattern analysis and event correlations
4. **Reasoning**: Automated inference of implicit knowledge
5. **Querying**: Complex SPARQL queries for weather insights

This will bring your project to **100% compliance** with the cahier de charge knowledge engineering requirements!
