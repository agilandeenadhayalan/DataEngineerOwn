"""
Tests for your transformation logic.

RUN:  cd project && python -m pytest tests/ -v

WHY TEST DATA PIPELINES?
  A broken dashboard is embarrassing.
  A broken ML model making wrong predictions is dangerous.
  A broken financial pipeline is lawsuit territory.

  Tests catch bugs BEFORE they reach production.

REAL-WORLD:
  At Stripe, every data pipeline change requires passing tests
  before deployment. Their test suite includes:
    - Unit tests (does the function work?)
    - Data quality tests (are outputs valid?)
    - Schema tests (did the output structure change?)
"""

import copy
from src.transformations.transform import transform_weather_reading


# --- Sample API Response (copy of real OpenWeatherMap output) ---
SAMPLE_RAW = {
    "coord": {"lon": -0.1257, "lat": 51.5085},
    "weather": [
        {"id": 800, "main": "Clear", "description": "clear sky", "icon": "01d"}
    ],
    "base": "stations",
    "main": {
        "temp": 18.5,
        "feels_like": 17.2,
        "temp_min": 16.0,
        "temp_max": 20.1,
        "pressure": 1013,
        "humidity": 65,
    },
    "visibility": 10000,
    "wind": {"speed": 3.6, "deg": 220},
    "clouds": {"all": 10},
    "dt": 1705312800,
    "sys": {"country": "GB"},
    "name": "London",
    "_ingested_at": "2024-01-15T10:30:00+00:00",
    "_source": "openweathermap",
}


def test_basic_transform():
    """Does transform produce a valid result from clean input?"""
    result = transform_weather_reading(SAMPLE_RAW)

    assert result is not None, "Transform returned None for valid data!"
    assert result["city"] == "London"
    assert result["country"] == "GB"
    assert result["temperature"] == 18.5
    assert result["humidity"] == 65
    assert result["wind_speed"] == 3.6
    assert result["weather_condition"] == "Clear"


def test_missing_weather_list():
    """What happens when the weather list is empty?"""
    raw = SAMPLE_RAW.copy()
    raw["weather"] = []  # Empty weather list!

    result = transform_weather_reading(raw)

    # YOUR DECISION: Should this return None or a record with default values?
    # Either is valid — document your choice!
    if result is not None:
        assert result["weather_condition"] is not None or result["weather_condition"] == ""


def test_missing_wind_data():
    """What happens when wind data is missing?"""
    raw = SAMPLE_RAW.copy()
    raw.pop("wind")  # No wind data!

    result = transform_weather_reading(raw)

    # YOUR DECISION: Reject the whole reading? Or allow null wind values?
    if result is not None:
        # If you chose to keep it, wind fields should have a sensible default
        assert "wind_speed" in result


def test_extreme_temperature_rejected():
    """Clearly invalid temperature should be rejected."""
    raw = copy.deepcopy(SAMPLE_RAW)
    raw["main"]["temp"] = 999  # Impossible temperature!

    result = transform_weather_reading(raw)

    # This should return None — 999°C is not real weather
    assert result is None, "Should reject extreme temperatures!"


def test_timestamp_conversion():
    """Unix timestamp should be converted to ISO format datetime."""
    result = transform_weather_reading(SAMPLE_RAW)

    assert result is not None
    # recorded_at should be a datetime object or ISO string
    # The exact format depends on your implementation
    assert result["recorded_at"] is not None
