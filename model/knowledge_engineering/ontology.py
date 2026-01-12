"""
Weather Ontology Module using OWL/RDF.

Provides semantic representation of weather concepts, relationships,
and hierarchical classification using ontologies.
"""

import os
from datetime import datetime as dt
try:
    from owlready2 import *
    OWLREADY_AVAILABLE = True
except ImportError:
    OWLREADY_AVAILABLE = False
    print("Warning: owlready2 not installed. Ontology features disabled.")
    print("Install with: pip install owlready2")


class WeatherOntology:
    """Weather domain ontology using OWL for semantic knowledge representation."""
    
    def __init__(self, ontology_path="data/weather_ontology.owl"):
        if not OWLREADY_AVAILABLE:
            raise ImportError("owlready2 is required. Install with: pip install owlready2")
        
        self.ontology_path = ontology_path
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(ontology_path), exist_ok=True)
        
        # Create or load ontology
        if os.path.exists(ontology_path):
            self.onto = get_ontology(f"file://{os.path.abspath(ontology_path)}").load()
            print(f"✓ Loaded existing ontology from {ontology_path}")
        else:
            self.onto = get_ontology("http://weather.kulxi.ma/ontology.owl")
            self._create_classes()
            self._create_properties()
            self._create_individuals()
            self.onto.save(file=ontology_path)
            print(f"✓ Created new ontology at {ontology_path}")
    
    def _create_classes(self):
        """Define ontology classes (concepts) with hierarchical relationships."""
        with self.onto:
            # Top-level classes
            class WeatherPhenomenon(Thing):
                """Any observable weather condition or measurement."""
                pass
            
            class Location(Thing):
                """Geographic location with coordinates."""
                pass
            
            class TemporalEntity(Thing):
                """Time-related concept (date, period, etc)."""
                pass
            
            class Measurement(Thing):
                """Quantitative measurement with value and unit."""
                pass
            
            class EventType(Thing):
                """Classification of extreme weather events."""
                pass
            
            # Weather phenomenon hierarchy
            class Temperature(WeatherPhenomenon):
                """Temperature-related measurements and conditions."""
                pass
            
            class Precipitation(WeatherPhenomenon):
                """Any form of water falling from atmosphere."""
                pass
            
            class Wind(WeatherPhenomenon):
                """Air movement measurements."""
                pass
            
            class AtmosphericPressure(WeatherPhenomenon):
                """Pressure exerted by atmosphere."""
                pass
            
            class Humidity(WeatherPhenomenon):
                """Water vapor content in air."""
                pass
            
            class Visibility(WeatherPhenomenon):
                """Distance at which objects can be seen."""
                pass
            
            # Temperature subcategories
            class ExtremeHeat(Temperature):
                """Abnormally high temperatures."""
                pass
            
            class ExtremeCold(Temperature):
                """Abnormally low temperatures."""
                pass
            
            class MildTemperature(Temperature):
                """Comfortable temperature range."""
                pass
            
            # Precipitation types
            class Rain(Precipitation):
                """Liquid water precipitation."""
                pass
            
            class Snow(Precipitation):
                """Frozen crystal precipitation."""
                pass
            
            class Hail(Precipitation):
                """Frozen ice ball precipitation."""
                pass
            
            class Drought(Precipitation):
                """Prolonged absence of precipitation."""
                pass
            
            # Rain intensity levels
            class LightRain(Rain):
                """< 2.5 mm/hour."""
                pass
            
            class ModerateRain(Rain):
                """2.5 - 10 mm/hour."""
                pass
            
            class HeavyRain(Rain):
                """10 - 50 mm/hour."""
                pass
            
            class ExtremePrecipitation(Rain):
                """> 50 mm/hour."""
                pass
            
            # Wind categories (Beaufort scale inspired)
            class Calm(Wind):
                """< 1 m/s."""
                pass
            
            class LightWind(Wind):
                """1 - 5 m/s."""
                pass
            
            class ModerateWind(Wind):
                """5 - 10 m/s."""
                pass
            
            class StrongWind(Wind):
                """10 - 20 m/s."""
                pass
            
            class Storm(Wind):
                """> 20 m/s."""
                pass
            
            # Extreme event types
            class HeatWave(ExtremeHeat, EventType):
                """Prolonged period of excessively hot weather."""
                pass
            
            class ColdSpell(ExtremeCold, EventType):
                """Prolonged period of excessively cold weather."""
                pass
            
            class Flood(ExtremePrecipitation, EventType):
                """Overflow of water onto normally dry land."""
                pass
            
            class WindStorm(Storm, EventType):
                """Severe wind conditions."""
                pass
            
            class HeavySnowfall(Snow, EventType):
                """Significant accumulation of snow."""
                pass
            
            class Sandstorm(EventType):
                """Strong winds carrying sand (relevant for Morocco)."""
                pass
    
    def _create_properties(self):
        """Define ontology properties (relationships and attributes)."""
        with self.onto:
            # Object properties (relationships between classes)
            class hasWeatherPhenomenon(ObjectProperty):
                """Links location to observed weather phenomenon."""
                domain = [self.onto.Location]
                range = [self.onto.WeatherPhenomenon]
            
            class occursDuring(ObjectProperty):
                """Links phenomenon to time period."""
                domain = [self.onto.WeatherPhenomenon]
                range = [self.onto.TemporalEntity]
            
            class hasSeverityLevel(ObjectProperty):
                """Links event to severity classification."""
                domain = [self.onto.EventType]
            
            class affectsLocation(ObjectProperty):
                """Links event to affected geographic location."""
                domain = [self.onto.EventType]
                range = [self.onto.Location]
            
            class causes(ObjectProperty):
                """Causal relationship between phenomena."""
                domain = [self.onto.WeatherPhenomenon]
                range = [self.onto.EventType]
            
            class precedes(ObjectProperty):
                """Temporal precedence between events."""
                domain = [self.onto.EventType]
                range = [self.onto.EventType]
            
            class similarTo(ObjectProperty, SymmetricProperty):
                """Similarity relationship between events."""
                domain = [self.onto.EventType]
                range = [self.onto.EventType]
            
            # Data properties (attributes with literal values)
            class hasValue(DataProperty):
                """Numerical value of measurement."""
                domain = [self.onto.Measurement]
                range = [float]
            
            class hasUnit(DataProperty):
                """Unit of measurement."""
                domain = [self.onto.Measurement]
                range = [str]
            
            class hasThreshold(DataProperty):
                """Threshold value for event detection."""
                domain = [self.onto.EventType]
                range = [float]
            
            class hasDuration(DataProperty):
                """Duration in days."""
                domain = [self.onto.EventType]
                range = [int]
            
            class hasConfidence(DataProperty):
                """Prediction confidence (0-1)."""
                domain = [self.onto.EventType]
                range = [float]
            
            class hasLatitude(DataProperty):
                """Geographic latitude."""
                domain = [self.onto.Location]
                range = [float]
            
            class hasLongitude(DataProperty):
                """Geographic longitude."""
                domain = [self.onto.Location]
                range = [float]
            
            class hasTimestamp(DataProperty):
                """ISO timestamp."""
                domain = [self.onto.TemporalEntity]
                range = [str]
    
    def _create_individuals(self):
        """Create initial individuals (instances) for Moroccan cities and event templates."""
        with self.onto:
            # Moroccan cities
            casablanca = self.onto.Location("Casablanca")
            casablanca.hasLatitude = [33.5731]
            casablanca.hasLongitude = [-7.5898]
            
            beni_mellal = self.onto.Location("BeniMellal")
            beni_mellal.hasLatitude = [32.3372]
            beni_mellal.hasLongitude = [-6.3498]
            
            sale = self.onto.Location("Sale")
            sale.hasLatitude = [34.0531]
            sale.hasLongitude = [-6.7985]
            
            # Event type templates with thresholds
            heat_wave_template = self.onto.HeatWave("HeatWaveTemplate")
            heat_wave_template.hasThreshold = [40.0]
            heat_wave_template.hasDuration = [3]
            
            cold_spell_template = self.onto.ColdSpell("ColdSpellTemplate")
            cold_spell_template.hasThreshold = [5.0]
            cold_spell_template.hasDuration = [3]
            
            flood_template = self.onto.Flood("FloodTemplate")
            flood_template.hasThreshold = [100.0]
            flood_template.hasDuration = [1]
            
            wind_storm_template = self.onto.WindStorm("WindStormTemplate")
            wind_storm_template.hasThreshold = [20.0]
            wind_storm_template.hasDuration = [1]
    
    def add_forecast_event(self, event_type, location_name, value, confidence, timestamp=None):
        """
        Add new forecast event instance to ontology.
        
        Args:
            event_type (str): Type of event (heat_wave, cold_spell, flood, etc.)
            location_name (str): Name of affected location
            value (float): Measurement value that triggered event
            confidence (float): Prediction confidence (0-1)
            timestamp (str, optional): ISO timestamp
            
        Returns:
            Event individual instance
        """
        with self.onto:
            # Generate unique event name
            timestamp_str = timestamp or dt.now().strftime('%Y%m%d_%H%M%S')
            event_name = f"{event_type}_{location_name}_{timestamp_str}"
            
            # Create event based on type
            event_class_map = {
                "heat_wave": self.onto.HeatWave,
                "cold_spell": self.onto.ColdSpell,
                "flood": self.onto.Flood,
                "heavy_rain": self.onto.ExtremePrecipitation,
                "wind_storm": self.onto.WindStorm,
                "sandstorm": self.onto.Sandstorm
            }
            
            event_class = event_class_map.get(event_type, self.onto.EventType)
            event = event_class(event_name)
            
            # Set properties
            event.hasConfidence = [confidence]
            if timestamp:
                event.hasTimestamp = [timestamp]
            
            # Link to location
            location = self.onto.search_one(iri=f"*{location_name}")
            if location:
                event.affectsLocation = [location]
            
            # Save changes
            self.onto.save(file=self.ontology_path)
            
            return event
    
    def query_events_by_type(self, event_type):
        """
        Query all events of a specific type.
        
        Args:
            event_type (str): Event type class name (e.g., 'HeatWave')
            
        Returns:
            list: Event instances
        """
        event_class = getattr(self.onto, event_type, None)
        if event_class:
            return list(event_class.instances())
        return []
    
    def query_events_by_location(self, location_name):
        """
        Query all events affecting a specific location.
        
        Args:
            location_name (str): Location name
            
        Returns:
            list: Event instances
        """
        location = self.onto.search_one(iri=f"*{location_name}")
        if location:
            # Find all events affecting this location
            events = []
            for event in self.onto.EventType.instances():
                if location in event.affectsLocation:
                    events.append(event)
            return events
        return []
    
    def get_event_info(self, event):
        """
        Get detailed information about an event.
        
        Args:
            event: Event individual
            
        Returns:
            dict: Event information
        """
        return {
            'name': event.name,
            'type': event.__class__.__name__,
            'confidence': event.hasConfidence[0] if event.hasConfidence else None,
            'threshold': event.hasThreshold[0] if event.hasThreshold else None,
            'duration': event.hasDuration[0] if event.hasDuration else None,
            'locations': [loc.name for loc in event.affectsLocation] if event.affectsLocation else [],
            'timestamp': event.hasTimestamp[0] if event.hasTimestamp else None
        }
    
    def find_similar_events(self, event):
        """
        Find events similar to given event (same type, location).
        
        Args:
            event: Event individual
            
        Returns:
            list: Similar event instances
        """
        similar = []
        event_type = event.__class__
        
        for other_event in event_type.instances():
            if other_event != event:
                # Check location overlap
                if event.affectsLocation and other_event.affectsLocation:
                    if set(event.affectsLocation) & set(other_event.affectsLocation):
                        similar.append(other_event)
        
        return similar
    
    def get_ontology_stats(self):
        """Get statistics about ontology content."""
        return {
            'classes': len(list(self.onto.classes())),
            'individuals': len(list(self.onto.individuals())),
            'object_properties': len(list(self.onto.object_properties())),
            'data_properties': len(list(self.onto.data_properties())),
            'locations': len(list(self.onto.Location.instances())),
            'events': len(list(self.onto.EventType.instances()))
        }


if __name__ == '__main__':
    # Example usage and testing
    if OWLREADY_AVAILABLE:
        print("🧠 Testing Weather Ontology\n")
        
        # Create ontology
        ontology = WeatherOntology()
        
        # Show stats
        stats = ontology.get_ontology_stats()
        print(f"Ontology Statistics:")
        print(f"  Classes: {stats['classes']}")
        print(f"  Individuals: {stats['individuals']}")
        print(f"  Locations: {stats['locations']}")
        print(f"  Events: {stats['events']}\n")
        
        # Add forecast event
        print("Adding forecast event...")
        event = ontology.add_forecast_event(
            event_type="heat_wave",
            location_name="Casablanca",
            value=42.5,
            confidence=0.95
        )
        print(f"  Created: {event.name}\n")
        
        # Query events
        print("Querying heat wave events...")
        heat_waves = ontology.query_events_by_type("HeatWave")
        print(f"  Found {len(heat_waves)} heat wave events\n")
        
        # Query events by location
        print("Querying events for Casablanca...")
        casa_events = ontology.query_events_by_location("Casablanca")
        print(f"  Found {len(casa_events)} events")
        
        for evt in casa_events:
            info = ontology.get_event_info(evt)
            print(f"    - {info['type']}: confidence={info['confidence']}")
    else:
        print("❌ owlready2 not available. Install with: pip install owlready2")
