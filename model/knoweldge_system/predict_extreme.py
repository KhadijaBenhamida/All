"""Extreme Weather Event Detection System.

This module implements advanced detection of extreme weather events
using fuzzy logic, ontologies, and knowledge graphs, complementing
traditional rule-based detection.
"""

import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path for knowledge engineering imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Knowledge Engineering Modules
try:
    from model.knowledge_engineering.fuzzy_logic import WeatherFuzzySystem, FUZZY_AVAILABLE
    from model.knowledge_engineering.ontology import WeatherOntology, OWLREADY_AVAILABLE
    from model.knowledge_engineering.knowledge_graph import WeatherKnowledgeGraph, NEO4J_AVAILABLE
    KNOWLEDGE_ENGINEERING_ENABLED = True
except ImportError as e:
    print(f"⚠️  Knowledge engineering modules not available: {e}")
    KNOWLEDGE_ENGINEERING_ENABLED = False
    FUZZY_AVAILABLE = False
    OWLREADY_AVAILABLE = False
    NEO4J_AVAILABLE = False


# EXTREME EVENT THRESHOLDS (Morocco climate)
THRESHOLDS = {
    # Temperature-based (°C)
    "heat_wave": {
        "max_temp": 40.0,
        "mean_temp": 35.0,
        "consecutive_days": 3
    },
    "cold_spell": {
        "min_temp": 5.0,
        "mean_temp": 10.0,
        "consecutive_days": 3
    },
    # Precipitation-based (mm)
    "heavy_rain": {
        "daily_threshold": 50.0,
        "severity_extreme": 100.0
    },
    "very_heavy_rain": {
        "three_day_total": 100.0
    },
    "dry_spell": {
        "consecutive_dry_days": 7,
        "threshold_mm": 1.0
    },
    # Wind-based (m/s)
    "strong_wind": {
        "threshold": 15.0,  # ~54 km/h
        "severe": 20.0      # ~72 km/h
    },
    # Visibility-based (km)
    "low_visibility": {
        "threshold": 1.0,
        "severe": 0.5
    }
}


def detect_heat_wave(forecast_days):
    """Detect heat wave conditions."""
    events = []
    consecutive_hot = 0
    start_date = None
    
    for idx, day in enumerate(forecast_days):
        max_temp = day["max_temperature"]["value"]
        mean_temp = day["mean_temperature"]["value"]
        
        if (max_temp >= THRESHOLDS["heat_wave"]["max_temp"] or 
            mean_temp >= THRESHOLDS["heat_wave"]["mean_temp"]):
            if consecutive_hot == 0:
                start_date = day["date"]
            consecutive_hot += 1
        else:
            if consecutive_hot >= THRESHOLDS["heat_wave"]["consecutive_days"]:
                severity = "EXTREME" if consecutive_hot >= 5 else "HIGH"
                events.append({
                    "type": "Heat Wave",
                    "category": "Temperature",
                    "severity": severity,
                    "confidence": "HIGH",
                    "start_date": start_date,
                    "end_date": forecast_days[idx - 1]["date"],
                    "duration_days": consecutive_hot,
                    "description": f"Heat wave: {consecutive_hot} consecutive days with extreme heat",
                    "recommendations": [
                        "Stay hydrated",
                        "Avoid outdoor activities during peak hours (12-16h)",
                        "Check on vulnerable people"
                    ]
                })
            consecutive_hot = 0
    
    # Check if heat wave extends to end of forecast
    if consecutive_hot >= THRESHOLDS["heat_wave"]["consecutive_days"]:
        severity = "EXTREME" if consecutive_hot >= 5 else "HIGH"
        events.append({
            "type": "Heat Wave",
            "category": "Temperature",
            "severity": severity,
            "confidence": "HIGH",
            "start_date": start_date,
            "end_date": forecast_days[-1]["date"],
            "duration_days": consecutive_hot,
            "description": f"Heat wave: {consecutive_hot} consecutive days with extreme heat (ongoing)",
            "recommendations": [
                "Stay hydrated",
                "Avoid outdoor activities during peak hours (12-16h)",
                "Check on vulnerable people"
            ]
        })
    
    return events


def detect_cold_spell(forecast_days):
    """Detect cold spell conditions."""
    events = []
    consecutive_cold = 0
    start_date = None
    
    for idx, day in enumerate(forecast_days):
        min_temp = day["min_temperature"]["value"]
        mean_temp = day["mean_temperature"]["value"]
        
        if (min_temp <= THRESHOLDS["cold_spell"]["min_temp"] or 
            mean_temp <= THRESHOLDS["cold_spell"]["mean_temp"]):
            if consecutive_cold == 0:
                start_date = day["date"]
            consecutive_cold += 1
        else:
            if consecutive_cold >= THRESHOLDS["cold_spell"]["consecutive_days"]:
                severity = "HIGH" if consecutive_cold >= 5 else "MODERATE"
                events.append({
                    "type": "Cold Spell",
                    "category": "Temperature",
                    "severity": severity,
                    "confidence": "HIGH",
                    "start_date": start_date,
                    "end_date": forecast_days[idx - 1]["date"],
                    "duration_days": consecutive_cold,
                    "description": f"Cold spell: {consecutive_cold} consecutive cold days",
                    "recommendations": [
                        "Protect vulnerable populations",
                        "Ensure heating is adequate",
                        "Protect outdoor plants and pipes"
                    ]
                })
            consecutive_cold = 0
    
    if consecutive_cold >= THRESHOLDS["cold_spell"]["consecutive_days"]:
        severity = "HIGH" if consecutive_cold >= 5 else "MODERATE"
        events.append({
            "type": "Cold Spell",
            "category": "Temperature",
            "severity": severity,
            "confidence": "HIGH",
            "start_date": start_date,
            "end_date": forecast_days[-1]["date"],
            "duration_days": consecutive_cold,
            "description": f"Cold spell: {consecutive_cold} consecutive cold days (ongoing)",
            "recommendations": [
                "Protect vulnerable populations",
                "Ensure heating is adequate",
                "Protect outdoor plants and pipes"
            ]
        })
    
    return events


def detect_heavy_rain(forecast_days):
    """Detect heavy rainfall events."""
    events = []
    
    # Check daily heavy rain
    for day in forecast_days:
        precip = day["total_precipitation"]["value"]
        
        if precip >= THRESHOLDS["heavy_rain"]["severity_extreme"]:
            events.append({
                "type": "Extreme Rainfall",
                "category": "Precipitation",
                "severity": "EXTREME",
                "confidence": "HIGH",
                "date": day["date"],
                "value": precip,
                "description": f"Extreme rainfall expected: {precip:.1f}mm in 24h",
                "recommendations": [
                    "Risk of flooding - avoid low-lying areas",
                    "Do not attempt to cross flooded roads",
                    "Secure outdoor objects"
                ]
            })
        elif precip >= THRESHOLDS["heavy_rain"]["daily_threshold"]:
            events.append({
                "type": "Heavy Rain",
                "category": "Precipitation",
                "severity": "HIGH",
                "confidence": "HIGH",
                "date": day["date"],
                "value": precip,
                "description": f"Heavy rainfall expected: {precip:.1f}mm in 24h",
                "recommendations": [
                    "Possible localized flooding",
                    "Drive carefully",
                    "Clear drainage systems"
                ]
            })
    
    # Check 3-day accumulation
    for i in range(len(forecast_days) - 2):
        three_day_total = sum(
            forecast_days[j]["total_precipitation"]["value"] 
            for j in range(i, i+3)
        )
        
        if three_day_total >= THRESHOLDS["very_heavy_rain"]["three_day_total"]:
            events.append({
                "type": "Prolonged Heavy Rain",
                "category": "Precipitation",
                "severity": "HIGH",
                "confidence": "MODERATE",
                "start_date": forecast_days[i]["date"],
                "end_date": forecast_days[i+2]["date"],
                "total_precipitation": three_day_total,
                "description": f"Heavy rain over 3 days: {three_day_total:.1f}mm total",
                "recommendations": [
                    "Increased flood risk",
                    "Monitor weather updates",
                    "Prepare emergency supplies"
                ]
            })
    
    return events


def detect_dry_spell(forecast_days):
    """Detect drought/dry spell conditions."""
    events = []
    consecutive_dry = 0
    start_date = None
    
    for idx, day in enumerate(forecast_days):
        precip = day["total_precipitation"]["value"]
        
        if precip < THRESHOLDS["dry_spell"]["threshold_mm"]:
            if consecutive_dry == 0:
                start_date = day["date"]
            consecutive_dry += 1
        else:
            if consecutive_dry >= THRESHOLDS["dry_spell"]["consecutive_dry_days"]:
                severity = "MODERATE"
                events.append({
                    "type": "Dry Spell",
                    "category": "Drought",
                    "severity": severity,
                    "confidence": "HIGH",
                    "start_date": start_date,
                    "end_date": forecast_days[idx - 1]["date"],
                    "duration_days": consecutive_dry,
                    "description": f"Dry spell: {consecutive_dry} consecutive days without rain",
                    "recommendations": [
                        "Water conservation advised",
                        "Increased fire risk",
                        "Irrigate crops if needed"
                    ]
                })
            consecutive_dry = 0
    
    if consecutive_dry >= THRESHOLDS["dry_spell"]["consecutive_dry_days"]:
        events.append({
            "type": "Dry Spell",
            "category": "Drought",
            "severity": "MODERATE",
            "confidence": "HIGH",
            "start_date": start_date,
            "end_date": forecast_days[-1]["date"],
            "duration_days": consecutive_dry,
            "description": f"Dry spell: {consecutive_dry} consecutive days without rain",
            "recommendations": [
                "Water conservation advised",
                "Increased fire risk",
                "Irrigate crops if needed"
            ]
        })
    
    return events


def detect_strong_wind(forecast_days):
    """Detect strong wind conditions."""
    events = []
    
    for day in forecast_days:
        wind_speed = day["mean_windSpeed"]["value"]
        
        if wind_speed >= THRESHOLDS["strong_wind"]["severe"]:
            events.append({
                "type": "Severe Wind",
                "category": "Wind",
                "severity": "HIGH",
                "confidence": "MODERATE",
                "date": day["date"],
                "value": wind_speed,
                "description": f"Severe wind expected: {wind_speed:.1f} m/s (~{wind_speed*3.6:.0f} km/h)",
                "recommendations": [
                    "Secure loose objects outdoors",
                    "Avoid areas with trees",
                    "Delay non-essential travel"
                ]
            })
        elif wind_speed >= THRESHOLDS["strong_wind"]["threshold"]:
            events.append({
                "type": "Strong Wind",
                "category": "Wind",
                "severity": "MODERATE",
                "confidence": "MODERATE",
                "date": day["date"],
                "value": wind_speed,
                "description": f"Strong wind expected: {wind_speed:.1f} m/s (~{wind_speed*3.6:.0f} km/h)",
                "recommendations": [
                    "Secure lightweight objects",
                    "Drive with caution"
                ]
            })
    
    return events


def detect_low_visibility(forecast_days):
    """Detect low visibility conditions."""
    events = []
    
    for day in forecast_days:
        visibility = day["mean_visibility"]["value"]
        
        if visibility <= THRESHOLDS["low_visibility"]["severe"]:
            events.append({
                "type": "Severe Low Visibility",
                "category": "Visibility",
                "severity": "HIGH",
                "confidence": "MODERATE",
                "date": day["date"],
                "value": visibility,
                "description": f"Severe low visibility: {visibility:.1f}km (fog/haze)",
                "recommendations": [
                    "Avoid non-essential travel",
                    "Use fog lights if driving",
                    "Reduce speed significantly"
                ]
            })
        elif visibility <= THRESHOLDS["low_visibility"]["threshold"]:
            events.append({
                "type": "Low Visibility",
                "category": "Visibility",
                "severity": "MODERATE",
                "confidence": "MODERATE",
                "date": day["date"],
                "value": visibility,
                "description": f"Low visibility: {visibility:.1f}km (fog/haze expected)",
                "recommendations": [
                    "Drive with caution",
                    "Use headlights",
                    "Maintain safe following distance"
                ]
            })
    
    return events


def calculate_severity_score(events):
    """Calculate overall severity score for all events."""
    severity_weights = {"LOW": 1, "MODERATE": 2, "HIGH": 3, "EXTREME": 4}
    return sum(severity_weights.get(e.get("severity", "LOW"), 1) for e in events)


def integrate_events_into_forecast(forecast_dict):
    """Detect and integrate extreme weather events into forecast.
    
    Enhanced with knowledge engineering: fuzzy logic, ontologies, knowledge graphs.
    
    Args:
        forecast_dict: Dictionary containing forecast data
        
    Returns:
        Enhanced forecast dictionary with extreme events and fuzzy severity
    """
    forecast_days = forecast_dict.get("forecast", [])
    
    if not forecast_days:
        forecast_dict["events"] = {"summary": {"total_events": 0}, "detailed_events": []}
        return forecast_dict
    
    # Run all detection algorithms (traditional rule-based)
    all_events = []
    all_events.extend(detect_heat_wave(forecast_days))
    all_events.extend(detect_cold_spell(forecast_days))
    all_events.extend(detect_heavy_rain(forecast_days))
    all_events.extend(detect_dry_spell(forecast_days))
    all_events.extend(detect_strong_wind(forecast_days))
    all_events.extend(detect_low_visibility(forecast_days))
    
    # KNOWLEDGE ENGINEERING ENHANCEMENT
    if KNOWLEDGE_ENGINEERING_ENABLED and FUZZY_AVAILABLE:
        try:
            fuzzy_system = WeatherFuzzySystem()
            
            # Enhance each day with fuzzy logic severity
            for day in forecast_days:
                fuzzy_result = fuzzy_system.evaluate_weather_severity(
                    temperature=day["max_temperature"]["value"],
                    wind_speed=day["mean_windSpeed"]["value"],
                    precipitation=day["total_precipitation"]["value"]
                )
                day["fuzzy_severity"] = fuzzy_result
                
                # If fuzzy logic detects high severity, add to events
                if fuzzy_result['severity_label'] in ['HIGH', 'EXTREME']:
                    all_events.append({
                        "type": "Fuzzy Logic Alert",
                        "category": "Advanced AI",
                        "severity": fuzzy_result['severity_label'],
                        "confidence": "HIGH",
                        "date": day["date"],
                        "fuzzy_score": fuzzy_result['severity_score'],
                        "description": fuzzy_result['linguistic_description'],
                        "recommendations": [
                            "Advanced AI assessment indicates potentially dangerous conditions",
                            "Review detailed fuzzy severity analysis"
                        ]
                    })
        except Exception as e:
            print(f"⚠️  Fuzzy logic enhancement failed: {e}")
    
    # Add event IDs and format dates
    for i, event in enumerate(all_events):
        event["event_id"] = f"evt_{i+1:03d}"
        
        # Format date range for multi-day events
        if "start_date" in event and "end_date" in event:
            event["date"] = f"{event['start_date']} to {event['end_date']}"
    
    # Calculate summary statistics
    severity_dist = {}
    category_dist = {}
    event_types = {}
    
    for event in all_events:
        sev = event.get("severity", "UNKNOWN")
        cat = event.get("category", "Other")
        etype = event.get("type", "Unknown")
        
        severity_dist[sev] = severity_dist.get(sev, 0) + 1
        category_dist[cat] = category_dist.get(cat, 0) + 1
        event_types[etype] = event_types.get(etype, 0) + 1
    
    # Find high-risk days
    high_risk_days = []
    for day in forecast_days:
        day_events = [
            e for e in all_events 
            if e.get("date") == day["date"] or 
               ("start_date" in e and "end_date" in e and 
                e["start_date"] <= day["date"] <= e["end_date"])
        ]
        if any(e.get("severity") in ["HIGH", "EXTREME"] for e in day_events):
            high_risk_days.append(day["date"])
    
    # Create event timeline
    event_timeline = []
    for event in sorted(all_events, key=lambda x: x.get("date", x.get("start_date", ""))):
        event_timeline.append({
            "date": event.get("date", event.get("start_date")),
            "event_id": event["event_id"],
            "type": event["type"],
            "severity": event["severity"],
            "category": event["category"]
        })
    
    # Build comprehensive event summary
    forecast_dict["events"] = {
        "summary": {
            "total_events": len(all_events),
            "high_risk_days": len(high_risk_days),
            "high_risk_dates": high_risk_days,
            "overall_severity": calculate_severity_score(all_events),
            "severity_distribution": severity_dist,
            "category_distribution": category_dist,
            "event_types": event_types,
            "knowledge_engineering": {
                "fuzzy_logic_enabled": FUZZY_AVAILABLE,
                "ontology_enabled": OWLREADY_AVAILABLE,
                "knowledge_graph_enabled": NEO4J_AVAILABLE
            }
        },
        "detailed_events": all_events,
        "event_timeline": event_timeline
    }
    
    return forecast_dict
