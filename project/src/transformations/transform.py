"""
Data Transformation — YOUR CODE GOES HERE.

This module transforms raw API responses into clean, database-ready records.

WHY IS THIS YOUR TASK?
  Transformation is the HEART of data engineering. It's where you make
  decisions about:
    - How to handle missing data (drop it? fill with defaults? flag it?)
    - How to standardize formats (timestamps, city names, units)
    - What to do with unexpected values (negative humidity? 999°C?)
    - What derived fields to create (comfort index? weather severity?)

  These decisions shape the quality of everything downstream:
  dashboards, ML models, business reports.

RAW API RESPONSE (what you receive):
  {
    "coord": {"lon": -0.1257, "lat": 51.5085},
    "weather": [{"id": 800, "main": "Clear", "description": "clear sky"}],
    "main": {
      "temp": 18.5,
      "feels_like": 17.2,
      "pressure": 1013,
      "humidity": 65,
      "temp_min": 16.0,
      "temp_max": 20.1
    },
    "wind": {"speed": 3.6, "deg": 220},
    "clouds": {"all": 10},
    "visibility": 10000,
    "dt": 1705312800,           ← Unix timestamp (seconds since 1970)
    "sys": {"country": "GB"},
    "name": "London",
    "_ingested_at": "2024-01-15T10:30:00+00:00",
    "_source": "openweathermap"
  }

EXPECTED OUTPUT (what the database needs):
  {
    "city": "London",
    "country": "GB",
    "temperature": 18.5,
    "feels_like": 17.2,
    "humidity": 65,
    "pressure": 1013,
    "wind_speed": 3.6,
    "wind_direction": 220,
    "weather_condition": "Clear",
    "weather_description": "clear sky",
    "clouds_percent": 10,
    "visibility_meters": 10000,
    "latitude": 51.5085,
    "longitude": -0.1257,
    "recorded_at": "2024-01-15T10:00:00+00:00",  ← Converted from unix ts
    "ingested_at": "2024-01-15T10:30:00+00:00"
  }
"""

from datetime import datetime, timezone


def transform_weather_reading(raw: dict) -> dict | None:
    """
    Transform a single raw API response into a database-ready record.

    YOUR TASK:
      Extract and clean the fields from the raw API response.
      Handle missing fields gracefully (the API doesn't always return everything).

    HINTS:
      - Use raw.get("key", default) to handle missing keys safely
      - Convert unix timestamp (raw["dt"]) to a datetime object:
            datetime.fromtimestamp(raw["dt"], tz=timezone.utc)
      - Weather info is in a list: raw["weather"][0]["main"]
        But what if the list is empty? Handle that edge case!

    THINGS TO CONSIDER:
      - Should you reject readings with missing temperature? Or keep them?
      - What if humidity is reported as -1? Is that valid?
      - Should city names be standardized? ("new york" vs "New York")

    Args:
        raw: The raw JSON response from OpenWeatherMap API

    Returns:
        A cleaned dict matching the database schema, or None if
        the data is too corrupt to use.
    """
    try:
        # 1. Extract location info
        city = raw.get("name", "Unknown")
        country = raw.get("sys", {}).get("country", "Unknown")
        latitude = raw.get("coord", {}).get("lat")
        longitude = raw.get("coord", {}).get("lon")

        # 2. Extract weather measurements
        main_data = raw.get("main", {})
        temperature = main_data.get("temp")
        feels_like = main_data.get("feels_like")
        humidity = main_data.get("humidity")
        pressure = main_data.get("pressure")

        # 3. Extract wind data
        wind_data = raw.get("wind", {})
        wind_speed = wind_data.get("speed")
        wind_direction = wind_data.get("deg")

        # 4. Extract weather condition
        #    raw["weather"] is a LIST — check before accessing [0]
        weather_list = raw.get("weather", [])
        if weather_list:
            weather_condition = weather_list[0].get("main", "Unknown")
            weather_description = weather_list[0].get("description", "")
        else:
            weather_condition = "Unknown"
            weather_description = ""

        # 5. Extract additional data
        clouds_percent = raw.get("clouds", {}).get("all")
        visibility_meters = raw.get("visibility")

        # 6. Convert timestamps
        recorded_at = datetime.fromtimestamp(raw["dt"], tz=timezone.utc).isoformat()
        ingested_at = raw.get("_ingested_at")

        # 7. Validate: reject clearly bad data
        if temperature is None:
            print(f"[WARN] Missing temperature for {city}, skipping")
            return None
        if temperature < -90 or temperature > 60:
            print(f"[WARN] Unrealistic temperature {temperature}°C for {city}, skipping")
            return None

        # 8. Return the cleaned record
        return {
            "city": city,
            "country": country,
            "temperature": temperature,
            "feels_like": feels_like,
            "humidity": humidity,
            "pressure": pressure,
            "wind_speed": wind_speed,
            "wind_direction": wind_direction,
            "weather_condition": weather_condition,
            "weather_description": weather_description,
            "clouds_percent": clouds_percent,
            "visibility_meters": visibility_meters,
            "latitude": latitude,
            "longitude": longitude,
            "recorded_at": recorded_at,
            "ingested_at": ingested_at,
        }

    except (KeyError, TypeError, ValueError) as e:
        print(f"[WARN] Failed to transform reading: {e}")
        return None


def transform_batch(raw_readings: list[dict]) -> list[dict]:
    """
    Transform a batch of raw readings, filtering out failures.

    This is already implemented — it calls YOUR transform_weather_reading
    function for each raw reading.
    """
    transformed = []
    failed = 0

    for raw in raw_readings:
        result = transform_weather_reading(raw)
        if result is not None:
            transformed.append(result)
        else:
            failed += 1

    print(f"Transformed: {len(transformed)} | Failed: {failed} | Total: {len(raw_readings)}")
    return transformed
