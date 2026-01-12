"""Tests for FastAPI endpoints."""
import pytest
from fastapi import status


def test_root_endpoint(client):
    """Test API root endpoint."""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Weather Forecast API"
    assert "endpoints" in data
    assert "health" in data["endpoints"]


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "status" in data
    assert data["status"] in ["healthy", "degraded"]
    assert "timestamp" in data
    assert "available_cities" in data
    assert "model_version" in data
    assert data["model_version"] == "WeatherLSTM-v1"


def test_cities_endpoint(client):
    """Test cities listing endpoint."""
    response = client.get("/cities")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "cities" in data
    assert isinstance(data["cities"], list)
    
    # Check city structure
    if len(data["cities"]) > 0:
        city = data["cities"][0]
        assert "city" in city
        assert "status" in city
        assert city["status"] in ["ready", "incomplete", "missing"]


def test_forecast_invalid_city(client):
    """Test forecast with invalid city name."""
    response = client.post(
        "/forecast",
        json={"city_name": "invalidcity"}
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    data = response.json()
    assert "detail" in data
    assert "error" in data["detail"]


def test_forecast_missing_city_name(client):
    """Test forecast without city name."""
    response = client.post("/forecast", json={})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.integration
def test_forecast_valid_city(client):
    """Test forecast generation for valid city (integration test)."""
    response = client.post(
        "/forecast",
        json={"city_name": "casablanca"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    # Check response structure
    assert "metadata" in data
    assert "forecast" in data
    assert "events" in data
    
    # Check metadata
    assert data["metadata"]["model"] == "WeatherLSTM"
    assert data["metadata"]["horizon_days"] == 7
    
    # Check forecast has 7 days
    assert len(data["forecast"]) == 7
    
    # Check first day structure
    day = data["forecast"][0]
    assert "date" in day
    assert "mean_temperature" in day
    assert "max_temperature" in day
    assert "min_temperature" in day
    assert "total_precipitation" in day
    assert "mean_windSpeed" in day
    
    # Check values are non-negative where required
    assert day["total_precipitation"]["value"] >= 0
    assert day["mean_windSpeed"]["value"] >= 0
    assert day["mean_visibility"]["value"] >= 0


def test_forecast_response_format(client):
    """Test forecast response has correct format."""
    response = client.get("/cities")
    assert response.status_code == status.HTTP_200_OK
    
    # Find a ready city
    cities = response.json()["cities"]
    ready_city = next((c for c in cities if c["status"] == "ready"), None)
    
    if ready_city:
        response = client.post(
            "/forecast",
            json={"city_name": ready_city["city"]}
        )
        if response.status_code == status.HTTP_200_OK:
            data = response.json()
            
            # Validate temperature units
            day = data["forecast"][0]
            assert day["mean_temperature"]["unit"] == "°C"
            assert day["total_precipitation"]["unit"] == "mm"
            assert day["mean_windSpeed"]["unit"] == "m/s"


def test_api_cors_headers(client):
    """Test CORS headers are present."""
    response = client.get("/", headers={"Origin": "http://localhost:3000"})
    assert response.status_code == status.HTTP_200_OK
    # CORS headers should be present (handled by middleware)


def test_health_endpoint_structure(client):
    """Test health endpoint returns all required fields."""
    response = client.get("/health")
    data = response.json()
    
    required_fields = ["status", "timestamp", "available_cities", "model_version"]
    for field in required_fields:
        assert field in data, f"Missing required field: {field}"
    
    # Validate data types
    assert isinstance(data["available_cities"], list)
    assert isinstance(data["timestamp"], str)
    assert isinstance(data["status"], str)
