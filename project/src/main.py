"""
Main Pipeline Runner — Phase 1

This is your first data pipeline! It follows the classic ETL pattern:
  Extract  → Fetch data from the Weather API
  Transform → Clean and structure the raw data
  Load     → Insert into PostgreSQL

RUN:
  cd project
  python -m src.main

WHAT HAPPENS:
  1. Validates configuration (API key set? DB reachable?)
  2. Fetches weather for all configured cities
  3. Saves raw responses (always keep raw data!)
  4. Transforms raw → clean records (YOUR code in transform.py)
  5. Loads clean records into PostgreSQL
  6. Logs the pipeline run for observability
"""

import time
from datetime import datetime, timezone

from src.ingestion.config import Config
from src.ingestion.weather_api import fetch_all_cities, save_raw_data
from src.transformations.transform import transform_batch
from src.utils.db import get_connection, insert_weather_readings


def log_pipeline_run(cities_attempted, cities_succeeded, duration, status, error=None):
    """Record this pipeline run in the ingestion_log table."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO ingestion_log
                        (cities_attempted, cities_succeeded, cities_failed,
                         duration_seconds, status, error_message)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        cities_attempted,
                        cities_succeeded,
                        cities_attempted - cities_succeeded,
                        duration,
                        status,
                        error,
                    ),
                )
            conn.commit()
    except Exception as e:
        print(f"[WARN] Failed to log pipeline run: {e}")


def run_pipeline():
    """
    Execute the full ETL pipeline once.

    This is the function you'll eventually call from Airflow (Phase 5).
    Keeping it as a clean function makes it easy to orchestrate later.
    """
    print("=" * 60)
    print(f"  Weather Pipeline — {datetime.now(timezone.utc).isoformat()}")
    print("=" * 60)

    start_time = time.time()

    # --- Step 0: Validate Configuration ---
    errors = Config.validate()
    if errors:
        for err in errors:
            print(f"[ERROR] {err}")
        print("\nSetup instructions:")
        print("  1. Copy .env.example to .env")
        print("  2. Get a free API key: https://openweathermap.org/api")
        print("  3. Add your key to .env")
        return

    # --- Step 1: EXTRACT (Fetch from API) ---
    print("\n[1/4] EXTRACT — Fetching weather data...")
    raw_data = fetch_all_cities()

    if not raw_data:
        duration = round(time.time() - start_time, 2)
        log_pipeline_run(len(Config.CITIES), 0, duration, "failed", "No data fetched")
        print("[ERROR] No data fetched. Exiting.")
        return

    # --- Step 2: SAVE RAW (Golden rule: always keep raw data) ---
    print("\n[2/4] SAVE RAW — Preserving original API responses...")
    save_raw_data(raw_data)

    # --- Step 3: TRANSFORM (Your code!) ---
    print("\n[3/4] TRANSFORM — Cleaning and structuring data...")
    clean_data = transform_batch(raw_data)

    if not clean_data:
        duration = round(time.time() - start_time, 2)
        log_pipeline_run(len(Config.CITIES), 0, duration, "failed", "Transform failed")
        print("[ERROR] No data survived transformation. Check transform.py")
        return

    # --- Step 4: LOAD (Insert into PostgreSQL) ---
    print("\n[4/4] LOAD — Inserting into PostgreSQL...")
    try:
        insert_weather_readings(clean_data)
    except Exception as e:
        duration = round(time.time() - start_time, 2)
        log_pipeline_run(len(Config.CITIES), 0, duration, "failed", str(e))
        print(f"[ERROR] Database load failed: {e}")
        return

    # --- Done! ---
    duration = round(time.time() - start_time, 2)
    log_pipeline_run(len(Config.CITIES), len(clean_data), duration, "success")

    print("\n" + "=" * 60)
    print(f"  Pipeline complete!")
    print(f"  Cities: {len(clean_data)}/{len(Config.CITIES)} succeeded")
    print(f"  Duration: {duration}s")
    print(f"  Next: Open pgAdmin at http://localhost:5050")
    print(f"         Run queries from src/database/queries.sql")
    print("=" * 60)


if __name__ == "__main__":
    run_pipeline()
