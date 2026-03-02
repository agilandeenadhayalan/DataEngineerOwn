"""
Configuration loader for the data pipeline.

WHY a separate config module?
  - Centralizes all configuration in one place
  - Makes it easy to switch between environments (dev/prod)
  - Keeps secrets out of code (loaded from .env)

REAL-WORLD PATTERN:
  In production, you'd use a secrets manager (AWS Secrets Manager,
  HashiCorp Vault) instead of .env files. But the principle is the
  same: never hardcode secrets.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file relative to this file's location (project root)
# This works regardless of where you run the script from
_project_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(_project_root / ".env", override=True)


class Config:
    """
    All configuration values live here.
    Access pattern: Config.OPENWEATHER_API_KEY
    """

    # --- API Configuration ---
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    # --- Database Configuration ---
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
    POSTGRES_DB = os.getenv("POSTGRES_DB", "weather_db")
    POSTGRES_USER = os.getenv("POSTGRES_USER", "dataeng")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "dataeng123")

    # --- Cities to Monitor ---
    CITIES = [
        city.strip()
        for city in os.getenv("CITIES", "London,New York,Tokyo").split(",")
    ]

    # --- Retry Configuration ---
    # WHY retry? APIs fail. Networks are unreliable.
    # Exponential backoff: wait 1s, then 2s, then 4s...
    # This prevents hammering a struggling API.
    MAX_RETRIES = 3
    RETRY_BACKOFF_SECONDS = 1  # Base wait time (doubles each retry)

    @classmethod
    def get_db_connection_string(cls):
        """Build PostgreSQL connection string."""
        return (
            f"host={cls.POSTGRES_HOST} "
            f"port={cls.POSTGRES_PORT} "
            f"dbname={cls.POSTGRES_DB} "
            f"user={cls.POSTGRES_USER} "
            f"password={cls.POSTGRES_PASSWORD}"
        )

    @classmethod
    def validate(cls):
        """Check that required config values are set."""
        errors = []
        if not cls.OPENWEATHER_API_KEY or cls.OPENWEATHER_API_KEY == "your_api_key_here":
            errors.append("OPENWEATHER_API_KEY is not set in .env")
        if not cls.CITIES:
            errors.append("CITIES is not set in .env")
        return errors
