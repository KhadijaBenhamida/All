"""
Knowledge Engineering Module for Weather Forecasting System.

This module provides advanced knowledge representation and reasoning capabilities:
- Fuzzy Logic: Linguistic severity classification
- Ontologies: Semantic weather concepts (OWL/RDF)
- Knowledge Graphs: Historical pattern analysis (Neo4j)
"""

from .fuzzy_logic import WeatherFuzzySystem
from .ontology import WeatherOntology
from .knowledge_graph import WeatherKnowledgeGraph

__all__ = ['WeatherFuzzySystem', 'WeatherOntology', 'WeatherKnowledgeGraph']
