-- ============================================================
-- SQL ANALYTICS QUERIES — Practice & Learn
-- ============================================================
-- Run these in pgAdmin (http://localhost:5050) or psql CLI.
-- Each query teaches a different SQL concept.
-- Try to understand WHAT it does before running it.
-- ============================================================


-- ============================================================
-- LEVEL 1: BASICS (Start Here)
-- ============================================================

-- Q1: What cities are we tracking?
-- CONCEPT: DISTINCT eliminates duplicates
SELECT DISTINCT city, country
FROM weather_readings
ORDER BY city;


-- Q2: What's the most recent reading for each city?
-- CONCEPT: Aggregate functions + GROUP BY
SELECT
    city,
    MAX(recorded_at) AS latest_reading,
    COUNT(*) AS total_readings
FROM weather_readings
GROUP BY city;


-- Q3: Average temperature per city (last 7 days)
-- CONCEPT: WHERE with date filtering, ROUND for readability
SELECT
    city,
    ROUND(AVG(temperature)::numeric, 1) AS avg_temp_celsius,
    ROUND(MIN(temperature)::numeric, 1) AS min_temp,
    ROUND(MAX(temperature)::numeric, 1) AS max_temp
FROM weather_readings
WHERE recorded_at >= NOW() - INTERVAL '7 days'
GROUP BY city
ORDER BY avg_temp_celsius DESC;


-- ============================================================
-- LEVEL 2: INTERMEDIATE
-- ============================================================

-- Q4: Hourly temperature pattern per city
-- CONCEPT: EXTRACT to pull parts of a timestamp
-- REAL-WORLD: Useful for "when is the hottest hour of the day?"
SELECT
    city,
    EXTRACT(HOUR FROM recorded_at) AS hour_of_day,
    ROUND(AVG(temperature)::numeric, 1) AS avg_temp,
    COUNT(*) AS readings
FROM weather_readings
GROUP BY city, EXTRACT(HOUR FROM recorded_at)
ORDER BY city, hour_of_day;


-- Q5: Days where temperature changed more than 10°C
-- CONCEPT: HAVING filters groups (WHERE filters rows)
-- REAL-WORLD: Extreme weather detection
SELECT
    city,
    DATE(recorded_at) AS date,
    MIN(temperature) AS min_temp,
    MAX(temperature) AS max_temp,
    MAX(temperature) - MIN(temperature) AS temp_range
FROM weather_readings
GROUP BY city, DATE(recorded_at)
HAVING MAX(temperature) - MIN(temperature) > 10
ORDER BY temp_range DESC;


-- Q6: Pipeline health — ingestion gaps
-- CONCEPT: Using ingestion_log to monitor your pipeline
-- REAL-WORLD: Every data team monitors pipeline reliability
SELECT
    DATE(run_timestamp) AS date,
    COUNT(*) AS total_runs,
    SUM(cities_succeeded) AS total_succeeded,
    SUM(cities_failed) AS total_failed,
    ROUND(
        100.0 * SUM(cities_succeeded) / NULLIF(SUM(cities_attempted), 0),
        1
    ) AS success_rate_pct
FROM ingestion_log
GROUP BY DATE(run_timestamp)
ORDER BY date DESC;


-- ============================================================
-- LEVEL 3: WINDOW FUNCTIONS (The SQL Superpower)
-- ============================================================
-- Window functions are what separate junior from senior SQL users.
-- They compute a value across a SET of rows related to the current row,
-- WITHOUT collapsing the rows (unlike GROUP BY).

-- Q7: Temperature change from previous reading (per city)
-- CONCEPT: LAG() looks at the previous row
-- REAL-WORLD: "Is the temperature rising or falling?"
SELECT
    city,
    recorded_at,
    temperature,
    LAG(temperature) OVER (
        PARTITION BY city
        ORDER BY recorded_at
    ) AS prev_temperature,
    ROUND(
        (temperature - LAG(temperature) OVER (
            PARTITION BY city
            ORDER BY recorded_at
        ))::numeric, 1
    ) AS temp_change
FROM weather_readings
ORDER BY city, recorded_at DESC
LIMIT 50;


-- Q8: Rank cities by average temperature each day
-- CONCEPT: RANK() assigns a ranking within a partition
-- REAL-WORLD: "Which city was hottest today?"
SELECT
    date,
    city,
    avg_temp,
    RANK() OVER (
        PARTITION BY date
        ORDER BY avg_temp DESC
    ) AS temp_rank
FROM daily_weather_summary
ORDER BY date DESC, temp_rank;


-- Q9: Running average (7-day moving average per city)
-- CONCEPT: Window frame — ROWS BETWEEN
-- REAL-WORLD: Smooths out daily noise to see trends.
--   Stock prices, user growth, revenue — all use moving averages.
SELECT
    city,
    date,
    avg_temp,
    ROUND(
        AVG(avg_temp) OVER (
            PARTITION BY city
            ORDER BY date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        )::numeric, 1
    ) AS moving_avg_7day
FROM daily_weather_summary
ORDER BY city, date;


-- Q10: Cumulative readings count per city over time
-- CONCEPT: Running total with SUM() OVER
-- REAL-WORLD: "How fast is our data growing?"
SELECT
    city,
    DATE(recorded_at) AS date,
    COUNT(*) AS daily_readings,
    SUM(COUNT(*)) OVER (
        PARTITION BY city
        ORDER BY DATE(recorded_at)
    ) AS cumulative_readings
FROM weather_readings
GROUP BY city, DATE(recorded_at)
ORDER BY city, date;


-- ============================================================
-- LEVEL 4: CTEs & ADVANCED PATTERNS
-- ============================================================

-- Q11: Cities with temperature anomalies
-- CONCEPT: CTE (Common Table Expression) — modular SQL
-- WHY CTE over subquery?
--   - Readable (named, self-documenting steps)
--   - Reusable (reference the CTE multiple times)
--   - Debuggable (run each CTE independently)
WITH city_stats AS (
    -- Step 1: Calculate each city's normal temperature range
    SELECT
        city,
        AVG(temperature) AS mean_temp,
        STDDEV(temperature) AS stddev_temp
    FROM weather_readings
    GROUP BY city
),
anomalies AS (
    -- Step 2: Find readings > 2 standard deviations from mean
    SELECT
        w.city,
        w.recorded_at,
        w.temperature,
        s.mean_temp,
        s.stddev_temp,
        ABS(w.temperature - s.mean_temp) / NULLIF(s.stddev_temp, 0) AS z_score
    FROM weather_readings w
    JOIN city_stats s ON w.city = s.city
    WHERE s.stddev_temp > 0
)
SELECT
    city,
    recorded_at,
    ROUND(temperature::numeric, 1) AS temperature,
    ROUND(mean_temp::numeric, 1) AS city_mean,
    ROUND(z_score::numeric, 2) AS z_score,
    CASE
        WHEN z_score > 3 THEN 'EXTREME'
        WHEN z_score > 2 THEN 'ANOMALY'
        ELSE 'NORMAL'
    END AS classification
FROM anomalies
WHERE z_score > 2
ORDER BY z_score DESC;


-- Q12: Longest streak of "hot days" per city
-- CONCEPT: Gaps and islands problem — a classic SQL challenge
-- REAL-WORLD: "How many consecutive days was it above 30°C?"
-- This pattern is used for: consecutive login days, uptime streaks,
-- winning streaks in sports, etc.
WITH daily_hot AS (
    SELECT
        city,
        DATE(recorded_at) AS date,
        MAX(temperature) AS max_temp,
        CASE WHEN MAX(temperature) > 30 THEN 1 ELSE 0 END AS is_hot
    FROM weather_readings
    GROUP BY city, DATE(recorded_at)
),
streaks AS (
    SELECT
        city,
        date,
        is_hot,
        -- The "islands" trick: subtract a row number from the date.
        -- Consecutive hot days will have the same group_id.
        date - (ROW_NUMBER() OVER (
            PARTITION BY city, is_hot
            ORDER BY date
        ))::int AS group_id
    FROM daily_hot
    WHERE is_hot = 1
)
SELECT
    city,
    MIN(date) AS streak_start,
    MAX(date) AS streak_end,
    COUNT(*) AS streak_days
FROM streaks
GROUP BY city, group_id
HAVING COUNT(*) >= 2
ORDER BY streak_days DESC;


-- ============================================================
-- BONUS: EXPLAIN ANALYZE (Understanding Query Performance)
-- ============================================================
-- Run this to see HOW PostgreSQL executes your query.
-- Look for:
--   - Seq Scan = scanning ALL rows (slow on big tables)
--   - Index Scan = using an index (fast)
--   - Actual time = real execution time in milliseconds
--   - Rows = how many rows were processed

-- Example: Compare with and without index usage
EXPLAIN ANALYZE
SELECT * FROM weather_readings
WHERE city = 'London'
AND recorded_at >= NOW() - INTERVAL '24 hours';
