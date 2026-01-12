"""Tests for CRUD operations."""
import pytest
from datetime import date, datetime
from model import crud


def test_create_city(test_db):
    """Test creating a new city."""
    city = crud.create_city(
        db=test_db,
        name="testcity",
        latitude=33.5731,
        longitude=-7.5898,
        country="Morocco"
    )
    
    assert city.id is not None
    assert city.name == "testcity"
    assert city.latitude == 33.5731
    assert city.longitude == -7.5898
    assert city.country == "Morocco"


def test_get_city_by_name(test_db, sample_city_data):
    """Test retrieving city by name."""
    # Create city
    created = crud.create_city(db=test_db, **sample_city_data)
    
    # Retrieve it
    retrieved = crud.get_city_by_name(test_db, sample_city_data["name"])
    
    assert retrieved is not None
    assert retrieved.id == created.id
    assert retrieved.name == sample_city_data["name"]


def test_get_city_by_name_case_insensitive(test_db, sample_city_data):
    """Test city retrieval is case-insensitive."""
    crud.create_city(db=test_db, **sample_city_data)
    
    # Try different cases
    lower = crud.get_city_by_name(test_db, sample_city_data["name"].lower())
    upper = crud.get_city_by_name(test_db, sample_city_data["name"].upper())
    mixed = crud.get_city_by_name(test_db, sample_city_data["name"].title())
    
    assert lower is not None
    assert upper is not None
    assert mixed is not None
    assert lower.id == upper.id == mixed.id


def test_get_cities(test_db):
    """Test getting all cities."""
    # Create multiple cities
    crud.create_city(test_db, "city1", 30.0, -7.0)
    crud.create_city(test_db, "city2", 31.0, -8.0)
    crud.create_city(test_db, "city3", 32.0, -9.0)
    
    cities = crud.get_cities(test_db)
    assert len(cities) >= 3


def test_create_forecast(test_db, sample_city_data):
    """Test creating a forecast."""
    city = crud.create_city(db=test_db, **sample_city_data)
    
    forecast_data = {
        "day1": {"temp": 25.0, "precip": 0.0},
        "day2": {"temp": 26.0, "precip": 5.0}
    }
    
    events_data = {
        "total_events": 1,
        "events": [{"type": "Heat Wave", "severity": "MODERATE"}]
    }
    
    metadata = {"model": "WeatherLSTM", "version": "v1"}
    
    forecast = crud.create_forecast(
        db=test_db,
        city_id=city.id,
        forecast_date=date(2025, 8, 25),
        forecast_data=forecast_data,
        events_data=events_data,
        metadata=metadata,
        model_version="WeatherLSTM-v1",
        horizon_days=7
    )
    
    assert forecast.id is not None
    assert forecast.city_id == city.id
    assert forecast.forecast_date == date(2025, 8, 25)
    assert forecast.model_version == "WeatherLSTM-v1"
    assert forecast.horizon_days == 7
    assert forecast.forecast_data == forecast_data
    assert forecast.events_data == events_data
    assert forecast.forecast_metadata == metadata


def test_get_latest_forecast(test_db, sample_city_data):
    """Test retrieving the latest forecast for a city."""
    city = crud.create_city(db=test_db, **sample_city_data)
    
    # Create two forecasts
    forecast1 = crud.create_forecast(
        db=test_db,
        city_id=city.id,
        forecast_date=date(2025, 8, 24),
        forecast_data={"data": "old"}
    )
    
    forecast2 = crud.create_forecast(
        db=test_db,
        city_id=city.id,
        forecast_date=date(2025, 8, 25),
        forecast_data={"data": "new"}
    )
    
    latest = crud.get_latest_forecast(test_db, city.id)
    
    assert latest is not None
    assert latest.id == forecast2.id
    assert latest.forecast_data["data"] == "new"


def test_create_weather_event(test_db, sample_city_data):
    """Test creating a weather event."""
    city = crud.create_city(db=test_db, **sample_city_data)
    
    forecast = crud.create_forecast(
        db=test_db,
        city_id=city.id,
        forecast_date=date(2025, 8, 25),
        forecast_data={"test": "data"}
    )
    
    event = crud.create_weather_event(
        db=test_db,
        forecast_id=forecast.id,
        city_id=city.id,
        event_type="Heat Wave",
        severity="HIGH",
        start_date=date(2025, 8, 26),
        end_date=date(2025, 8, 28),
        duration_days=3,
        description="Extreme heat expected",
        recommendations=["Stay hydrated", "Avoid sun exposure"],
        confidence="HIGH"
    )
    
    assert event.id is not None
    assert event.forecast_id == forecast.id
    assert event.city_id == city.id
    assert event.event_type == "Heat Wave"
    assert event.severity == "HIGH"
    assert event.duration_days == 3
    assert len(event.recommendations) == 2


def test_update_city_forecast_time(test_db, sample_city_data):
    """Test updating city's last forecast timestamp."""
    city = crud.create_city(db=test_db, **sample_city_data)
    
    initial_time = city.last_forecast_at
    
    # Update timestamp
    crud.update_city_forecast_time(test_db, city.id)
    
    # Refresh to get updated value
    test_db.refresh(city)
    
    assert city.last_forecast_at is not None
    if initial_time:
        assert city.last_forecast_at > initial_time


def test_get_events_by_forecast(test_db, sample_city_data):
    """Test retrieving all events for a forecast."""
    city = crud.create_city(db=test_db, **sample_city_data)
    
    forecast = crud.create_forecast(
        db=test_db,
        city_id=city.id,
        forecast_date=date(2025, 8, 25),
        forecast_data={"test": "data"}
    )
    
    # Create multiple events
    for i in range(3):
        crud.create_weather_event(
            db=test_db,
            forecast_id=forecast.id,
            city_id=city.id,
            event_type=f"Event{i}",
            severity="MODERATE",
            start_date=date(2025, 8, 25 + i)
        )
    
    events = crud.get_events_by_forecast(test_db, forecast.id)
    assert len(events) == 3


def test_get_forecasts_by_city(test_db, sample_city_data):
    """Test retrieving all forecasts for a city."""
    city = crud.create_city(db=test_db, **sample_city_data)
    
    # Create multiple forecasts
    for i in range(5):
        crud.create_forecast(
            db=test_db,
            city_id=city.id,
            forecast_date=date(2025, 8, 20 + i),
            forecast_data={"day": i}
        )
    
    forecasts = crud.get_forecasts_by_city(test_db, city.id, limit=10)
    assert len(forecasts) == 5
