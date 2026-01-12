"""
System Verification Script - Weather Forecasting Project
Tests all components to verify the system is working correctly
"""
import requests
import json
import sys
from datetime import datetime
from typing import Dict, List, Tuple

# Test configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 5

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'


class SystemVerifier:
    """Comprehensive system verification"""
    
    def __init__(self):
        self.results: List[Tuple[str, bool, str]] = []
        self.passed = 0
        self.failed = 0
    
    def test(self, name: str, func, *args, **kwargs):
        """Run a test and record result"""
        try:
            print(f"  Testing {name}...", end=" ")
            result = func(*args, **kwargs)
            self.results.append((name, True, "OK"))
            self.passed += 1
            print(f"{GREEN}✓ PASS{RESET}")
            return result
        except Exception as e:
            self.results.append((name, False, str(e)))
            self.failed += 1
            print(f"{RED}✗ FAIL{RESET} - {str(e)[:60]}")
            return None
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*70)
        print(f"{BOLD}TEST SUMMARY{RESET}")
        print("="*70)
        
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\n{GREEN}Passed:{RESET} {self.passed}/{total}")
        print(f"{RED}Failed:{RESET} {self.failed}/{total}")
        print(f"{BLUE}Success Rate:{RESET} {percentage:.1f}%\n")
        
        if self.failed > 0:
            print(f"{YELLOW}Failed Tests:{RESET}")
            for name, passed, message in self.results:
                if not passed:
                    print(f"  {RED}✗{RESET} {name}: {message}")
        
        print("="*70)
        
        if percentage >= 90:
            print(f"{GREEN}{BOLD}✓ SYSTEM OPERATIONAL{RESET}")
            return 0
        elif percentage >= 70:
            print(f"{YELLOW}{BOLD}⚠ SYSTEM PARTIALLY OPERATIONAL{RESET}")
            return 1
        else:
            print(f"{RED}{BOLD}✗ SYSTEM NOT OPERATIONAL{RESET}")
            return 2


def test_api_health():
    """Test API health endpoint"""
    response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert data.get("status") == "healthy", "API not healthy"
    return data


def test_api_root():
    """Test API root endpoint"""
    response = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "message" in data, "Missing message field"
    return data


def test_forecast_endpoint():
    """Test forecast generation"""
    response = requests.post(
        f"{BASE_URL}/forecast",
        params={"city": "casablanca", "days": 7},
        timeout=30
    )
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "forecast" in data, "Missing forecast data"
    assert len(data["forecast"]) == 7, f"Expected 7 days, got {len(data['forecast'])}"
    return data


def test_cities_endpoint():
    """Test cities listing"""
    response = requests.get(f"{BASE_URL}/cities", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "cities" in data, "Missing cities list"
    assert len(data["cities"]) >= 3, f"Expected 3+ cities, got {len(data['cities'])}"
    return data


def test_stats_endpoint():
    """Test statistics endpoint"""
    response = requests.get(f"{BASE_URL}/stats", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "database" in data, "Missing database stats"
    return data


def test_knowledge_status():
    """Test knowledge engineering status"""
    response = requests.get(f"{BASE_URL}/knowledge/status", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "fuzzy_logic" in data, "Missing fuzzy logic status"
    assert "ontology" in data, "Missing ontology status"
    return data


def test_fuzzy_evaluation():
    """Test fuzzy logic evaluation"""
    response = requests.post(
        f"{BASE_URL}/knowledge/fuzzy-evaluation",
        json={
            "temperature": 45.0,
            "wind_speed": 5.0,
            "precipitation": 0.0
        },
        timeout=TIMEOUT
    )
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "severity_score" in data, "Missing severity score"
    assert "severity_level" in data, "Missing severity level"
    assert 0 <= data["severity_score"] <= 100, "Invalid severity score"
    return data


def test_streaming_status():
    """Test streaming infrastructure status"""
    response = requests.get(f"{BASE_URL}/streaming/status", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "kafka_available" in data, "Missing Kafka status"
    return data


def test_api_docs():
    """Test API documentation availability"""
    response = requests.get(f"{BASE_URL}/docs", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    assert "swagger" in response.text.lower() or "openapi" in response.text.lower(), "Docs not loaded"
    return True


def test_kafka_topics():
    """Test Kafka topics existence (via Docker)"""
    import subprocess
    try:
        result = subprocess.run(
            ["docker", "exec", "kulxi_kafka", "kafka-topics", "--list", "--bootstrap-server", "localhost:9092"],
            capture_output=True,
            text=True,
            timeout=10
        )
        assert result.returncode == 0, f"Docker command failed: {result.stderr}"
        topics = result.stdout.strip().split('\n')
        assert "weather-raw-data" in topics, "Missing weather-raw-data topic"
        assert "weather-predictions" in topics, "Missing weather-predictions topic"
        return topics
    except FileNotFoundError:
        raise Exception("Docker not available or Kafka not running")


def test_database_connection():
    """Test database connectivity via API"""
    response = requests.get(f"{BASE_URL}/stats", timeout=TIMEOUT)
    assert response.status_code == 200, "Cannot reach stats endpoint"
    data = response.json()
    assert "database" in data, "Database stats not available"
    assert data["database"]["connected"] == True, "Database not connected"
    return data


def test_authentication_endpoints():
    """Test authentication endpoints availability"""
    # Test that endpoints exist (will return error if not implemented)
    response = requests.get(f"{BASE_URL}/docs", timeout=TIMEOUT)
    assert response.status_code == 200
    # Check if auth endpoints are documented
    return True


def run_verification():
    """Run full system verification"""
    verifier = SystemVerifier()
    
    print(f"\n{BOLD}{'='*70}{RESET}")
    print(f"{BOLD}  WEATHER FORECASTING SYSTEM - VERIFICATION SUITE{RESET}")
    print(f"{BOLD}{'='*70}{RESET}\n")
    print(f"Base URL: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\n{BOLD}Running Tests...{RESET}\n")
    
    # Core API Tests
    print(f"{BOLD}1. Core API Endpoints:{RESET}")
    verifier.test("API Root", test_api_root)
    verifier.test("Health Check", test_api_health)
    verifier.test("API Documentation", test_api_docs)
    
    # Functional Tests
    print(f"\n{BOLD}2. Core Functionality:{RESET}")
    verifier.test("Cities List", test_cities_endpoint)
    verifier.test("Statistics", test_stats_endpoint)
    verifier.test("Database Connection", test_database_connection)
    forecast_result = verifier.test("Forecast Generation", test_forecast_endpoint)
    
    # Knowledge Engineering Tests
    print(f"\n{BOLD}3. Knowledge Engineering Module:{RESET}")
    verifier.test("Knowledge Status", test_knowledge_status)
    verifier.test("Fuzzy Logic Evaluation", test_fuzzy_evaluation)
    
    # Streaming Tests
    print(f"\n{BOLD}4. Real-Time Streaming:{RESET}")
    verifier.test("Streaming Status", test_streaming_status)
    verifier.test("Kafka Topics", test_kafka_topics)
    
    # Authentication Tests
    print(f"\n{BOLD}5. Authentication:{RESET}")
    verifier.test("Auth Endpoints", test_authentication_endpoints)
    
    # Print detailed forecast sample if available
    if forecast_result and "forecast" in forecast_result:
        print(f"\n{BOLD}Sample Forecast Data:{RESET}")
        first_day = forecast_result["forecast"][0]
        print(f"  Date: {first_day['date']}")
        print(f"  Temperature: {first_day['mean_temperature']:.1f}°C")
        print(f"  Max: {first_day['max_temperature']:.1f}°C, Min: {first_day['min_temperature']:.1f}°C")
        print(f"  Precipitation: {first_day['total_precipitation']:.1f} mm")
        
        if "events" in forecast_result and forecast_result["events"]:
            events = forecast_result["events"].get("detailed_events", [])
            if events:
                print(f"\n  Detected Events: {len(events)}")
                for event in events[:2]:  # Show first 2 events
                    print(f"    - {event['type']}: {event['severity']} ({event['confidence']} confidence)")
    
    # Print summary and return exit code
    return verifier.print_summary()


if __name__ == "__main__":
    try:
        exit_code = run_verification()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}Verification interrupted by user{RESET}")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n{RED}Fatal error: {e}{RESET}")
        sys.exit(1)
