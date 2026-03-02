"""
Database connection utilities.

WHY a separate DB utility?
  - Connection management in one place
  - Easy to swap databases later (e.g., move to cloud)
  - Connection pooling can be added here when needed

REAL-WORLD PATTERN:
  Production systems use connection pools (e.g., pgbouncer, or
  SQLAlchemy's pool) because creating a new connection for every
  query is expensive (~50ms per connection).
  For learning, single connections are fine.
"""

import psycopg2
from contextlib import contextmanager

from src.ingestion.config import Config


@contextmanager
def get_connection():
    """
    Context manager for database connections.

    Usage:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")

    WHY a context manager?
      - Guarantees the connection is closed, even if an error occurs
      - Prevents connection leaks (a common production bug)
      - The 'with' pattern makes the code self-documenting
    """
    conn = None
    try:
        conn = psycopg2.connect(Config.get_db_connection_string())
        yield conn
    except psycopg2.OperationalError as e:
        print(f"[ERROR] Database connection failed: {e}")
        print("  → Is PostgreSQL running? Try: docker-compose up -d")
        raise
    finally:
        if conn is not None:
            conn.close()


def insert_weather_readings(readings: list[dict]):
    """
    Insert transformed weather readings into PostgreSQL.

    WHY batch insert instead of one-by-one?
      - 1 INSERT with 50 rows is ~10x faster than 50 separate INSERTs
      - Each INSERT has overhead: network round-trip, transaction commit
      - At scale (millions of rows), this difference is huge

    ALTERNATIVE: COPY command
      - Even faster for bulk loading (100x faster for large datasets)
      - We'll use this in Phase 3 with Spark
    """
    if not readings:
        print("[WARN] No readings to insert")
        return

    insert_sql = """
        INSERT INTO weather_readings (
            city, country, temperature, feels_like,
            humidity, pressure, wind_speed, wind_direction,
            weather_condition, weather_description,
            clouds_percent, visibility_meters,
            latitude, longitude, recorded_at, ingested_at
        ) VALUES (
            %(city)s, %(country)s, %(temperature)s, %(feels_like)s,
            %(humidity)s, %(pressure)s, %(wind_speed)s, %(wind_direction)s,
            %(weather_condition)s, %(weather_description)s,
            %(clouds_percent)s, %(visibility_meters)s,
            %(latitude)s, %(longitude)s, %(recorded_at)s, %(ingested_at)s
        )
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            for reading in readings:
                cur.execute(insert_sql, reading)
        conn.commit()

    print(f"Inserted {len(readings)} readings into database")
