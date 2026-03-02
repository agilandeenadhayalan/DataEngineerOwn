"""
Weather Data Ingestion — Fetching from OpenWeatherMap API.

THIS IS THE CORE OF PHASE 1.
You'll learn:
  1. How to call REST APIs with proper error handling
  2. Retry logic with exponential backoff
  3. Rate limiting (respect API limits)
  4. Raw data preservation (always save raw before transforming)

REAL-WORLD CONTEXT:
  At Spotify, ingestion scripts like this pull data from hundreds of
  sources. The pattern is always the same:
    Fetch → Validate → Save Raw → Transform → Load

  The "Save Raw" step is crucial. If your transformation has a bug,
  you can re-transform from raw data without re-fetching.
"""

import json
import time
import requests
from datetime import datetime, timezone
from pathlib import Path

from src.ingestion.config import Config


def fetch_weather_for_city(city: str) -> dict | None:
    """
    Fetch current weather data for a single city.

    WHY return None on failure instead of raising an exception?
      - In a pipeline fetching 50 cities, one failure shouldn't
        stop the other 49. We log the error and continue.
      - This is called "partial failure tolerance" — a key pattern
        in data engineering.

    ALTERNATIVE APPROACH:
      - Raise exceptions and use a try/except at a higher level
      - Better for critical data where missing one city is unacceptable
    """

    params = {
        "q": city,
        "appid": Config.OPENWEATHER_API_KEY,
        "units": "metric",  # Celsius. Use "imperial" for Fahrenheit
    }

    # --- Retry with Exponential Backoff ---
    for attempt in range(Config.MAX_RETRIES):
        try:
            response = requests.get(
                Config.OPENWEATHER_BASE_URL,
                params=params,
                timeout=10,  # Never make API calls without a timeout!
            )

            # --- HTTP Status Code Handling ---
            # 200 = Success
            # 401 = Bad API key
            # 404 = City not found
            # 429 = Rate limited (too many requests)
            # 500+ = Server error (retry makes sense)

            if response.status_code == 200:
                data = response.json()
                # Add metadata for tracking
                data["_ingested_at"] = datetime.now(timezone.utc).isoformat()
                data["_source"] = "openweathermap"
                return data

            elif response.status_code == 401:
                print(f"[ERROR] Invalid API key. Check your .env file.")
                return None  # Don't retry — key won't fix itself

            elif response.status_code == 404:
                print(f"[WARN] City not found: {city}")
                return None  # Don't retry — city name is wrong

            elif response.status_code == 429:
                # Rate limited — wait longer before retrying
                wait_time = Config.RETRY_BACKOFF_SECONDS * (2 ** attempt) * 2
                print(f"[WARN] Rate limited. Waiting {wait_time}s...")
                time.sleep(wait_time)

            else:
                # Server error — retry with backoff
                wait_time = Config.RETRY_BACKOFF_SECONDS * (2 ** attempt)
                print(
                    f"[WARN] HTTP {response.status_code} for {city}. "
                    f"Retry {attempt + 1}/{Config.MAX_RETRIES} in {wait_time}s"
                )
                time.sleep(wait_time)

        except requests.exceptions.Timeout:
            wait_time = Config.RETRY_BACKOFF_SECONDS * (2 ** attempt)
            print(f"[WARN] Timeout for {city}. Retry in {wait_time}s")
            time.sleep(wait_time)

        except requests.exceptions.ConnectionError:
            wait_time = Config.RETRY_BACKOFF_SECONDS * (2 ** attempt)
            print(f"[WARN] Connection error for {city}. Retry in {wait_time}s")
            time.sleep(wait_time)

    print(f"[ERROR] Failed to fetch {city} after {Config.MAX_RETRIES} retries")
    return None


def fetch_all_cities() -> list[dict]:
    """
    Fetch weather for all configured cities.

    Returns a list of successful responses (failed cities are skipped).
    """
    results = []
    for city in Config.CITIES:
        print(f"Fetching weather for: {city}")
        data = fetch_weather_for_city(city)
        if data:
            results.append(data)
        # Small delay between cities to respect rate limits
        # WHY? Free tier = 60 calls/minute. Being polite to APIs matters.
        time.sleep(1)

    print(f"\nFetched {len(results)}/{len(Config.CITIES)} cities successfully")
    return results


def save_raw_data(data: list[dict]) -> Path:
    """
    Save raw API responses to a JSON file.

    WHY SAVE RAW DATA?
      This is the #1 rule of data engineering:
      "Always keep the raw data. You can re-transform, but you can't re-fetch."

      Real-world scenario:
        Monday: You transform temperature from Celsius to Fahrenheit
        Tuesday: You discover the API already returned Celsius and you
                 double-converted. Oops!
        Fix: Re-run transformation on raw data. No need to re-fetch.

    FILE NAMING PATTERN:
      raw/weather/2024-01-15T10-30-00.json
      This is "partitioned by timestamp" — makes it easy to find and replay.
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    raw_dir = Path("data/raw/weather")
    raw_dir.mkdir(parents=True, exist_ok=True)

    file_path = raw_dir / f"{timestamp}.json"
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    print(f"Raw data saved to: {file_path}")
    return file_path
