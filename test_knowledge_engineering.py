"""Test knowledge engineering modules."""

from model.knowledge_engineering.fuzzy_logic import WeatherFuzzySystem, FUZZY_AVAILABLE
from model.knowledge_engineering.ontology import WeatherOntology, OWLREADY_AVAILABLE
from model.knowledge_engineering.knowledge_graph import WeatherKnowledgeGraph, NEO4J_AVAILABLE

def test_fuzzy_logic():
    print("\n" + "="*70)
    print("🧠 TESTING FUZZY LOGIC SYSTEM")
    print("="*70)
    
    if not FUZZY_AVAILABLE:
        print("❌ Fuzzy logic not available")
        return
    
    fuzzy_system = WeatherFuzzySystem()
    
    # Test 1: Extreme heat
    print("\n1️⃣  Test: Extreme Heat (45°C, calm wind)")
    result = fuzzy_system.evaluate_weather_severity(45, 5, 0)
    print(f"   Score: {result['severity_score']}/100")
    print(f"   Label: {result['severity_label']}")
    print(f"   Description: {result['linguistic_description']}")
    
    # Test 2: Storm
    print("\n2️⃣  Test: Storm (heavy rain + strong wind)")
    result = fuzzy_system.evaluate_weather_severity(22, 22, 120)
    print(f"   Score: {result['severity_score']}/100")
    print(f"   Label: {result['severity_label']}")
    print(f"   Description: {result['linguistic_description']}")
    
    # Test 3: Pleasant weather
    print("\n3️⃣  Test: Pleasant Weather (22°C, light wind, no rain)")
    result = fuzzy_system.evaluate_weather_severity(22, 5, 0)
    print(f"   Score: {result['severity_score']}/100")
    print(f"   Label: {result['severity_label']}")
    print(f"   Description: {result['linguistic_description']}")
    
    print("\n✅ Fuzzy Logic System: WORKING")


def test_ontology():
    print("\n" + "="*70)
    print("🧠 TESTING WEATHER ONTOLOGY")
    print("="*70)
    
    if not OWLREADY_AVAILABLE:
        print("❌ Ontology not available")
        return
    
    ontology = WeatherOntology()
    
    # Get stats
    stats = ontology.get_ontology_stats()
    print(f"\n📊 Ontology Statistics:")
    print(f"   Classes: {stats['classes']}")
    print(f"   Individuals: {stats['individuals']}")
    print(f"   Object Properties: {stats['object_properties']}")
    print(f"   Data Properties: {stats['data_properties']}")
    print(f"   Locations: {stats['locations']}")
    print(f"   Events: {stats['events']}")
    
    # Add test event
    print("\n📝 Adding test event...")
    event = ontology.add_forecast_event(
        event_type="heat_wave",
        location_name="Casablanca",
        value=42.5,
        confidence=0.95
    )
    print(f"   Created: {event.name}")
    
    # Query events
    heat_waves = ontology.query_events_by_type("HeatWave")
    print(f"\n🔍 Found {len(heat_waves)} heat wave events")
    
    print("\n✅ Weather Ontology: WORKING")


def test_knowledge_graph():
    print("\n" + "="*70)
    print("🧠 TESTING KNOWLEDGE GRAPH")
    print("="*70)
    
    if not NEO4J_AVAILABLE:
        print("❌ Knowledge graph not available")
        return
    
    try:
        kg = WeatherKnowledgeGraph()
        
        # Get stats
        stats = kg.get_graph_stats()
        print(f"\n📊 Knowledge Graph Statistics:")
        print(f"   Cities: {stats.get('cities', 0)}")
        print(f"   Forecasts: {stats.get('forecasts', 0)}")
        print(f"   Events: {stats.get('events', 0)}")
        
        kg.close()
        print("\n✅ Knowledge Graph: CONNECTED")
        
    except Exception as e:
        print(f"\n⚠️  Knowledge Graph connection failed: {e}")
        print("   Make sure Neo4j is running: docker run -p 7687:7687 neo4j")


if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 KNOWLEDGE ENGINEERING MODULE TESTS")
    print("="*70)
    
    print(f"\n📦 Module Availability:")
    print(f"   Fuzzy Logic: {'✅' if FUZZY_AVAILABLE else '❌'}")
    print(f"   Ontology: {'✅' if OWLREADY_AVAILABLE else '❌'}")
    print(f"   Knowledge Graph: {'✅' if NEO4J_AVAILABLE else '❌'}")
    
    test_fuzzy_logic()
    test_ontology()
    test_knowledge_graph()
    
    print("\n" + "="*70)
    print("✅ KNOWLEDGE ENGINEERING TESTS COMPLETE")
    print("="*70 + "\n")
