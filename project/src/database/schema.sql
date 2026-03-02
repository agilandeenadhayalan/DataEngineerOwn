-- ============================================================
-- WEATHER DATABASE SCHEMA
-- ============================================================
-- This file runs automatically when PostgreSQL starts for the
-- first time (via docker-compose volume mount).
--
-- DESIGN DECISIONS EXPLAINED:
--   1. TIMESTAMPTZ over TIMESTAMP → Always store UTC timestamps
--   2. SERIAL primary key → Auto-incrementing integer (simple, fast)
--   3. Separate recorded_at vs ingested_at → Know WHEN the weather
--      was measured vs WHEN we stored it (latency tracking)
--   4. Indexes on city + recorded_at → Our most common query pattern
-- ============================================================

-- ============================================================
-- TABLE: weather_readings (our FACT table)
-- ============================================================
-- This stores one row per city per observation time.
--
-- REAL-WORLD CONSIDERATION:
--   At scale (millions of rows), you'd partition this table by
--   recorded_at (monthly partitions). PostgreSQL supports this
--   natively. We'll explore partitioning as data grows.
-- ============================================================
CREATE TABLE IF NOT EXISTS weather_readings (
    id              SERIAL PRIMARY KEY,

    -- Location data
    city            VARCHAR(100) NOT NULL,
    country         VARCHAR(10)  NOT NULL,
    latitude        DECIMAL(9,6),
    longitude       DECIMAL(9,6),

    -- Weather measurements
    temperature     DECIMAL(5,2),     -- Celsius
    feels_like      DECIMAL(5,2),     -- "Feels like" temperature
    humidity        INTEGER,          -- Percentage (0-100)
    pressure        INTEGER,          -- hPa (hectopascals)
    wind_speed      DECIMAL(5,2),     -- meters/second
    wind_direction  INTEGER,          -- Degrees (0-360)
    weather_condition   VARCHAR(50),  -- e.g., "Rain", "Clear", "Clouds"
    weather_description VARCHAR(200), -- e.g., "light rain", "scattered clouds"
    clouds_percent  INTEGER,          -- Cloud coverage percentage
    visibility_meters INTEGER,        -- Visibility in meters

    -- Timestamps
    -- WHY TWO TIMESTAMPS?
    --   recorded_at = when the weather was actually measured (from API)
    --   ingested_at = when WE stored it in our database
    --   The gap between these is your "pipeline latency"
    recorded_at     TIMESTAMPTZ NOT NULL,
    ingested_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Prevent duplicate entries for same city at same time
    UNIQUE(city, recorded_at)
);

-- ============================================================
-- INDEXES
-- ============================================================
-- WHY INDEXES?
--   Without: SELECT WHERE city = 'London' scans EVERY row (slow)
--   With:    PostgreSQL jumps directly to London rows (fast)
--
--   Trade-off: Indexes speed up reads but slow down writes
--   (the index must be updated on every INSERT).
--   Rule of thumb: Index columns you frequently filter/sort on.
--
-- REAL-WORLD:
--   Uber's PostgreSQL tables have 10-20 indexes per table.
--   They accept slower writes for much faster reads because
--   their read-to-write ratio is ~100:1.
-- ============================================================

-- Index for city-based queries ("all readings for London")
CREATE INDEX IF NOT EXISTS idx_weather_city
    ON weather_readings(city);

-- Index for time-range queries ("all readings from last 24 hours")
CREATE INDEX IF NOT EXISTS idx_weather_recorded_at
    ON weather_readings(recorded_at);

-- Composite index for the most common query pattern:
-- "London's temperature over the last 7 days"
-- WHY composite? One index handles both city + time filtering
CREATE INDEX IF NOT EXISTS idx_weather_city_time
    ON weather_readings(city, recorded_at DESC);

-- ============================================================
-- TABLE: ingestion_log (tracks pipeline runs)
-- ============================================================
-- WHY TRACK THIS?
--   - "Did the pipeline run at 6 AM today?" → Check this table
--   - "How many cities failed yesterday?" → Check this table
--   - This is a simple form of "pipeline observability"
--
-- REAL-WORLD:
--   Production pipelines have extensive logging: Datadog, Grafana,
--   PagerDuty alerts. This table is a learning-friendly version.
-- ============================================================
CREATE TABLE IF NOT EXISTS ingestion_log (
    id              SERIAL PRIMARY KEY,
    run_timestamp   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    cities_attempted INTEGER NOT NULL,
    cities_succeeded INTEGER NOT NULL,
    cities_failed   INTEGER NOT NULL,
    duration_seconds DECIMAL(8,2),
    status          VARCHAR(20) NOT NULL DEFAULT 'success',
    error_message   TEXT
);

-- ============================================================
-- VIEW: daily_weather_summary
-- ============================================================
-- WHY A VIEW?
--   A view is a "saved query" — it doesn't store data, it just
--   runs the query when you SELECT from it.
--   Great for frequently-used aggregations.
--
--   ALTERNATIVE: Materialized View
--     - Stores results (faster reads, but stale data)
--     - Needs REFRESH MATERIALIZED VIEW to update
--     - Use when the query is expensive and data doesn't need
--       to be real-time
-- ============================================================
CREATE OR REPLACE VIEW daily_weather_summary AS
SELECT
    city,
    DATE(recorded_at) AS date,
    ROUND(AVG(temperature)::numeric, 1)  AS avg_temp,
    ROUND(MIN(temperature)::numeric, 1)  AS min_temp,
    ROUND(MAX(temperature)::numeric, 1)  AS max_temp,
    ROUND(AVG(humidity)::numeric, 0)     AS avg_humidity,
    ROUND(AVG(wind_speed)::numeric, 1)   AS avg_wind_speed,
    COUNT(*)                              AS reading_count
FROM weather_readings
GROUP BY city, DATE(recorded_at);
