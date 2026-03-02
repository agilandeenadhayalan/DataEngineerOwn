# Data Engineering: Complete Learning Path
### Learn by Building | Understand the "Why" | Experiment with Alternatives

> **Philosophy**: Every tool exists because someone had a problem. Learn the problem first, then the tool makes sense.

---

## How This Path Works

Each topic follows this structure:

```
📌 THE PROBLEM     → What real-world pain does this solve?
🔧 THE SOLUTION    → The tool/method and how it works
🤔 WHY THIS?       → Why this approach over others
🔄 ALTERNATIVES    → Other tools that solve the same problem
🧪 EXPERIMENT      → Hands-on exercise you'll build
🏢 REAL-WORLD      → How companies actually use this
```

---

# ═══════════════════════════════════════════
# PHASE 1: THE LANGUAGE FOUNDATION (Weeks 1-4)
# ═══════════════════════════════════════════

## 1.1 Python for Data Engineering

### 📌 THE PROBLEM
You need a general-purpose language to:
- Pull data from APIs, files, databases
- Transform and clean messy data
- Glue different systems together
- Automate repetitive tasks

### 🔧 THE SOLUTION
Python — the "swiss army knife" of data engineering.

**What to learn (in order):**
```
Week 1:
├── Data structures (lists, dicts, sets) — your data lives here
├── File I/O (read/write CSV, JSON, Parquet)
├── Error handling (try/except) — APIs WILL fail
├── requests library — talking to APIs
├── datetime handling — timezone bugs will haunt you
└── Virtual environments (venv/poetry) — dependency isolation
```

### 🤔 WHY PYTHON?
| Reason | Explanation |
|--------|-------------|
| Ecosystem | pandas, PySpark, Airflow, dbt — all Python |
| Readability | Data pipelines are read 10x more than written |
| Community | Stack Overflow answer for every error you'll hit |
| Speed (enough) | Not the fastest, but fast enough with proper tools |
| Hiring | Most DE job postings list Python as #1 requirement |

### 🔄 ALTERNATIVES & WHEN THEY WIN

**Java**
- ✅ Better when: Building high-performance streaming apps, working with Hadoop ecosystem natively
- ❌ Worse when: Rapid prototyping, scripting, ad-hoc analysis
- 🏢 Used by: LinkedIn (Kafka is Java), Uber (core data infra)

**Scala**
- ✅ Better when: Heavy Spark workloads (Spark is written in Scala), functional programming fits your data transformations
- ❌ Worse when: Team is small, hiring is hard, quick scripts needed
- 🏢 Used by: Netflix (Spark jobs), Twitter (Scalding framework)

**Go**
- ✅ Better when: Building CLI tools, high-concurrency services, low-memory footprint needed
- ❌ Worse when: Data manipulation (no pandas equivalent), ML integration
- 🏢 Used by: CockroachDB, InfluxDB, Prometheus — all written in Go

**Rust**
- ✅ Better when: Extreme performance needed, building data tools (not pipelines)
- 🏢 Used by: Polars (pandas alternative), DataFusion (query engine)

### 🧪 EXPERIMENT 1.1: Build a Multi-Source Data Collector
```
Goal: Pull data from 3 different sources, handle failures, save locally

Source 1: REST API (OpenWeatherMap — free tier)
Source 2: CSV file download (government open data)
Source 3: Web scraping (if no API available)

What you'll discover:
- APIs have rate limits → you need retry logic + backoff
- CSV files have encoding issues → you need to handle UTF-8/Latin-1
- Dates come in 20 different formats → you need parsing strategies
- Some fields are missing → you need null handling decisions
```

### 🏢 REAL-WORLD EXAMPLES

**Spotify**: Python scripts ingest listening data from 400M+ users.
Their pipeline: User action → Event log → Python consumer → Data lake

**Airbnb**: Python is their primary DE language. They built an internal
library called "airflow" (yes, THE Apache Airflow) because their Python
pipelines needed better orchestration.

**Instagram**: Migrated from manual SQL scripts to Python-based pipelines
to handle the growth from 10M to 1B users. Python's flexibility let them
iterate pipeline logic quickly.

---

## 1.2 SQL — The Non-Negotiable Skill

### 📌 THE PROBLEM
Data lives in databases. You need to:
- Query existing data efficiently
- Design schemas that don't fall apart at scale
- Transform data inside the database (it's often faster than pulling it out)
- Communicate with analysts and business teams (they speak SQL)

### 🔧 THE SOLUTION
SQL — the 50-year-old language that refuses to die (for good reason).

**What to learn (in order):**
```
Week 2:
├── SELECT, WHERE, JOIN (INNER, LEFT, FULL) — daily bread
├── GROUP BY, HAVING, ORDER BY — aggregation
├── Subqueries vs CTEs — readability matters
├── Window functions (ROW_NUMBER, LAG, LEAD, RANK) — analytics power
├── EXPLAIN/ANALYZE — understand query performance
├── Indexing strategies — why some queries are 100x faster
└── Transaction isolation levels — what happens with concurrent writes
```

### 🤔 WHY SQL MATTERS MORE THAN YOU THINK
```
"The best data engineers I've hired were SQL experts first,
everything else second." — Staff DE at Stripe (paraphrased)
```

- SQL is **declarative**: you say WHAT you want, not HOW to get it
- The database optimizer figures out the best execution plan
- 90% of data transformations CAN be expressed in SQL
- dbt (the most popular transformation tool) is literally "SQL + templating"

### 🧪 EXPERIMENT 1.2: The Query Challenge
```
Using PostgreSQL with a realistic dataset (NYC Taxi data — 1B+ rows):

Level 1: Basic queries
  → "Total rides per borough per month"

Level 2: Window functions
  → "For each driver, what was their longest streak of consecutive
     days with rides?"

Level 3: Performance
  → Write a query, run EXPLAIN ANALYZE, add an index,
     measure the speedup. Document why it helped.

Level 4: Design
  → Redesign the taxi table into a star schema.
     Compare query speed before/after.
```

### 🏢 REAL-WORLD: How Facebook uses SQL
Facebook built Presto (now Trino) because their analysts needed to run
SQL on petabyte-scale data. Their philosophy: "If an analyst can write
SQL, they shouldn't need a data engineer for every question."

Today, Trino/Presto is used by Uber, Netflix, Airbnb, and LinkedIn —
all because SQL is the universal data language.

---

# ═══════════════════════════════════════════
# PHASE 2: DATABASES — WHERE DATA LIVES (Weeks 5-8)
# ═══════════════════════════════════════════

## 2.1 Relational Databases (RDBMS)

### 📌 THE PROBLEM
You need to store structured data with:
- Relationships between entities (users → orders → products)
- ACID guarantees (no half-completed transactions)
- Complex queries across multiple tables

### 🔧 THE SOLUTION: PostgreSQL (start here)

### 🤔 WHY POSTGRESQL OVER MYSQL?
| Factor | PostgreSQL | MySQL |
|--------|-----------|-------|
| Data types | Rich (JSONB, arrays, custom) | Basic |
| Compliance | Full SQL standard | Partial |
| Extensions | PostGIS, TimescaleDB, pg_vector | Limited |
| Analytics | Window functions, CTEs (mature) | Added later |
| Concurrency | MVCC (no read locks) | Depends on engine |

MySQL wins in: simpler setup, wider hosting support, WordPress/PHP ecosystem

### 🔄 ALTERNATIVES

**SQLite**
- ✅ Perfect for: Embedded apps, prototyping, testing, edge computing
- ❌ Not for: Concurrent writes, multi-user access
- 🏢 Used by: Every smartphone (Android + iOS use SQLite internally)

**SQL Server**
- ✅ Perfect for: Microsoft-heavy enterprises, .NET ecosystem
- 🏢 Used by: Banks, insurance companies, government

**CockroachDB**
- ✅ Perfect for: Global distribution, survives datacenter failures
- 🏢 Used by: DoorDash (multi-region), Netflix (global)

### 🧪 EXPERIMENT 2.1: Design a Real Schema
```
Scenario: You're building the database for an e-commerce platform.

Step 1: Design tables for users, products, orders, reviews, inventory
Step 2: Apply normalization (3NF) — understand WHY each normal form exists
Step 3: Add indexes — measure query time before/after
Step 4: Insert 1 million fake rows (use Python's Faker library)
Step 5: Write analytical queries and optimize them
Step 6: Deliberately break things:
   - What happens during concurrent updates to inventory?
   - What if a transaction fails halfway?
   - How do you handle soft deletes vs hard deletes?
```

---

## 2.2 Non-Relational Databases (NoSQL)

### 📌 THE PROBLEM
Not all data fits neatly into tables:
- User profiles with varying fields (some have LinkedIn, some don't)
- Real-time session data (needs microsecond reads)
- Massive time-series data (billions of sensor readings)
- Graph relationships (social networks, recommendations)

### 🤔 THE CRITICAL QUESTION: When to Use NoSQL?

```
Flowchart:
                        ┌─────────────────────┐
                        │ What's your data     │
                        │ access pattern?      │
                        └──────────┬──────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
              Key-Value      Document       Relationships
              lookups       queries         traversal
                    │              │              │
                    ▼              ▼              ▼
                 Redis         MongoDB      Neo4j/Neptune

           Also consider:
           Time-series → InfluxDB, TimescaleDB
           Wide-column → Cassandra, HBase
           Search      → Elasticsearch
```

### 🔄 DEEP DIVE: MongoDB vs PostgreSQL JSONB

Many people use MongoDB when PostgreSQL JSONB would suffice:

| Scenario | Winner | Why |
|----------|--------|-----|
| Mixed relational + JSON | PostgreSQL | Joins + JSON in one DB |
| Pure document store, massive scale | MongoDB | Built for it |
| Need transactions across docs | PostgreSQL | Stronger ACID |
| Schema constantly evolving | MongoDB | Schema-less by nature |
| Small-medium data + JSON | PostgreSQL | One less database to manage |

### 🧪 EXPERIMENT 2.2: The Database Showdown
```
Same dataset (e-commerce), three databases:

Round 1: PostgreSQL
  → Insert 1M products, query "all electronics under $50 with 4+ stars"
  → Measure: insert time, query time, storage size

Round 2: MongoDB
  → Same data as JSON documents
  → Same query
  → Measure: insert time, query time, storage size

Round 3: Redis
  → Cache the top 100 products
  → Measure: read latency (hint: it'll be <1ms)

Document your findings. You'll discover:
- PostgreSQL is surprisingly good at JSON
- MongoDB shines when schema varies per document
- Redis is unbeatable for hot data but expensive for large datasets
```

### 🏢 REAL-WORLD: How Uber Chose Their Databases
Uber uses MULTIPLE databases for different purposes:
- PostgreSQL → Trip data, user profiles (relational)
- Cassandra → Real-time location data (massive write throughput)
- Redis → Session caching, surge pricing cache (speed)
- Elasticsearch → Search (finding restaurants, drivers)

**Key lesson**: There's no "best database." There's only the best
database FOR YOUR ACCESS PATTERN.

---

# ═══════════════════════════════════════════
# PHASE 3: DATA PROCESSING (Weeks 9-14)
# ═══════════════════════════════════════════

## 3.1 Batch Processing

### 📌 THE PROBLEM
You have terabytes of data. A single Python script running
`pandas.read_csv()` will crash with an out-of-memory error.
You need to process data that doesn't fit on one machine.

### 🤔 THE EVOLUTION (understand this timeline)
```
2004: Google publishes MapReduce paper
  └── "What if we split work across 1000 machines?"

2006: Hadoop (open-source MapReduce)
  └── Worked but painful. Java-heavy. Slow (disk-based).

2014: Apache Spark
  └── 100x faster than Hadoop (in-memory processing)
  └── Python API (PySpark) made it accessible

2017+: Cloud-native engines (BigQuery, Snowflake, Athena)
  └── "Why manage a cluster? Just run SQL on our platform."

2023+: DuckDB, Polars
  └── "Wait, modern laptops have 32GB RAM. Do we even need
       a cluster for most workloads?"
```

### 🔧 WHAT TO LEARN: Apache Spark (PySpark)

Even though cloud engines are popular, Spark teaches you distributed
computing CONCEPTS that apply everywhere:
- Partitioning (how data is split across machines)
- Shuffle (the most expensive operation — data moving between machines)
- Lazy evaluation (build a plan, then execute)
- Catalyst optimizer (Spark's query optimizer — similar to SQL's)

### 🔄 ALTERNATIVES: When Each Wins

**pandas (single machine)**
- ✅ Data fits in memory (<10GB), quick exploration
- ❌ Crashes on large datasets, no distribution

**Polars (single machine, modern)**
- ✅ 5-10x faster than pandas, lazy evaluation, Rust-powered
- ❌ Newer ecosystem, fewer integrations
- 🏢 Growing fast — many companies adopting for medium data

**DuckDB (single machine, SQL)**
- ✅ Run SQL on local files (CSV, Parquet), amazingly fast
- ❌ Single machine only
- 🏢 Perfect for data exploration and small-medium pipelines

**Apache Spark (distributed)**
- ✅ Petabyte scale, mature ecosystem, PySpark
- ❌ Complex setup, overkill for small data, cluster management
- 🏢 Netflix, Uber, Airbnb — anyone with TB+ data

**BigQuery / Snowflake / Databricks (managed)**
- ✅ No infra management, auto-scaling, SQL interface
- ❌ Vendor lock-in, costs can spike, less control
- 🏢 Most modern companies prefer managed solutions

### 🧪 EXPERIMENT 3.1: Process the NYC Taxi Dataset (4 Ways)
```
Dataset: NYC Yellow Taxi Trip Data (~50GB total, use 1 year = ~10GB)
Download: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

Task: "Calculate average tip percentage by pickup zone, hour of day,
       and day of week for the entire year"

Method 1: pandas
  → Try loading the full year. Watch what happens.
  → Then try chunked processing. Note the complexity.

Method 2: DuckDB
  → Write SQL directly on Parquet files. No loading needed.
  → Time it. Be amazed.

Method 3: PySpark (local mode)
  → Same transformation in Spark.
  → Notice: lazy evaluation, execution plan, partitioning.

Method 4: Polars
  → Same transformation. Compare API style to pandas.

DOCUMENT: Speed, memory usage, code complexity, ease of debugging.
```

### 🏢 REAL-WORLD: Netflix's Batch Processing

Netflix processes ~1 petabyte/day for:
- Recommendation model training (what should you watch?)
- A/B test analysis (did the new thumbnail improve clicks?)
- Content valuation (is this show worth renewing?)

They use Spark on AWS EMR, triggered by custom schedulers.
Key insight: Their Spark jobs are optimized for COST, not just speed.
A job that's 10% slower but uses 50% fewer machines saves millions/year.

---

## 3.2 Stream Processing (Real-Time)

### 📌 THE PROBLEM
Batch processing has a delay. Some use cases can't wait:
- Fraud detection (must block transaction in <100ms)
- Live dashboards (executives want real-time metrics)
- IoT monitoring (factory sensor reading abnormal → alert NOW)
- Surge pricing (Uber needs to know demand RIGHT NOW)

### 🤔 BATCH vs STREAM: The Mental Model
```
BATCH (like a mail truck):
  ┌─────────────────────────────────────────────┐
  │ Collect all letters → Sort → Deliver once   │
  │ Latency: hours      Cost: efficient         │
  └─────────────────────────────────────────────┘

STREAM (like a text message):
  ┌─────────────────────────────────────────────┐
  │ Each message delivered immediately           │
  │ Latency: milliseconds   Cost: more infra    │
  └─────────────────────────────────────────────┘

MICRO-BATCH (like email — Spark Streaming):
  ┌─────────────────────────────────────────────┐
  │ Collect for 1-10 seconds → Process batch    │
  │ Latency: seconds   Cost: middle ground      │
  └─────────────────────────────────────────────┘
```

### 🔧 THE CORE: Apache Kafka

Kafka is not just a messaging queue. It's a distributed commit log.
Think of it as an immutable, ordered, replayable event stream.

**Key concepts:**
```
Producer → [Topic (partitioned)] → Consumer Group
                  │
                  ├── Partition 0: [msg1, msg4, msg7, ...]
                  ├── Partition 1: [msg2, msg5, msg8, ...]
                  └── Partition 2: [msg3, msg6, msg9, ...]

Why partitions? → Parallelism. 3 partitions = 3 consumers working simultaneously.
Why immutable?  → Replayability. Made a bug? Reprocess from yesterday.
Why commit log? → Ordering guarantees within a partition.
```

### 🔄 ALTERNATIVES

**RabbitMQ**
- ✅ Better when: Simple task queues, message routing logic, smaller scale
- ❌ Worse when: Event replay, high throughput, stream processing
- 🤔 Mental model: Smart broker, dumb consumers (routes messages)

**Apache Kafka**
- ✅ Better when: Event streaming, high throughput, replay needed
- ❌ Worse when: Simple pub/sub, low message volume (overkill)
- 🤔 Mental model: Dumb broker, smart consumers (consumers track position)

**Apache Pulsar**
- ✅ Better when: Need both queue + stream semantics, multi-tenancy
- ❌ Worse when: Team already knows Kafka, smaller community
- 🏢 Used by: Splunk, Tencent, BIGO

**AWS Kinesis / GCP Pub/Sub**
- ✅ Better when: Already on that cloud, don't want to manage Kafka
- ❌ Worse when: Multi-cloud, need full Kafka ecosystem

**Redis Streams**
- ✅ Better when: Simple streaming, already using Redis, low latency
- ❌ Worse when: Durability is critical, very high volume

### 🧪 EXPERIMENT 3.2: Build a Real-Time Alert System
```
Scenario: You monitor air quality across 5 cities.

Step 1: Kafka Setup (Docker)
  → Create topic "air-quality-readings"
  → 5 partitions (one per city)

Step 2: Producer (Python)
  → Poll AQI API every 30 seconds
  → Publish readings to Kafka

Step 3: Consumer 1 — Storage
  → Read from Kafka → Write to PostgreSQL
  → This is your "streaming ETL"

Step 4: Consumer 2 — Alerting
  → Read from Kafka → If AQI > 150 → Send alert
  → Experiment: What if you need AQI > 150 for
    5 consecutive readings? (This is "stateful" processing)

Step 5: Consumer 3 — Aggregation
  → Calculate 1-hour rolling average per city
  → This teaches "windowing" — a core streaming concept

Step 6: Break Things (Learning moments!)
  → Kill a consumer mid-processing. What happens to messages?
  → Produce messages faster than consumer can handle. What now?
  → Rewind consumer offset to yesterday. Reprocess everything.

WHAT YOU'LL DISCOVER:
- "At-least-once" vs "exactly-once" delivery semantics
- Consumer lag (your consumer is falling behind)
- Backpressure (too much data, too little processing capacity)
- Offset management (where am I in the stream?)
```

### 🏢 REAL-WORLD: How Uber Uses Kafka

Uber's Kafka handles 7+ TRILLION messages per day:
- Every ride request → Kafka event
- Every GPS ping from a driver → Kafka event
- Every price calculation → Kafka event

Their architecture:
```
Rider App → API → Kafka → [Multiple Consumers]
                            ├── Matching Service (find a driver)
                            ├── Pricing Service (surge calculation)
                            ├── ETA Service (arrival prediction)
                            ├── Analytics (batch pipeline)
                            └── Fraud Detection (real-time ML)
```

One event, many consumers. That's the power of Kafka's commit log model.

---

# ═══════════════════════════════════════════
# PHASE 4: DATA LAKES & WAREHOUSES (Weeks 15-18)
# ═══════════════════════════════════════════

## 4.1 Understanding the Landscape

### 📌 THE PROBLEM
You now have data flowing from many sources. Where does it all go?

### 🤔 THE CRITICAL DISTINCTION
```
DATA LAKE                          DATA WAREHOUSE
─────────────                      ──────────────
Store everything, figure           Store structured data,
out later (schema-on-read)         ready for queries (schema-on-write)

Raw, messy, all formats            Clean, organized, modeled
Cheap storage (S3/GCS)             Expensive compute (Snowflake/BQ)
Data engineers live here           Analysts live here

Examples:                          Examples:
  S3 + Parquet files                 Snowflake
  Azure Data Lake                    BigQuery
  HDFS (older)                       Redshift

         ┌────────────────────────────────────┐
         │   LAKEHOUSE (modern approach)      │
         │   Best of both worlds:             │
         │   Lake storage + Warehouse queries │
         │   Examples: Databricks, Iceberg,   │
         │   Delta Lake, Apache Hudi          │
         └────────────────────────────────────┘
```

### 🤔 WHY THE LAKEHOUSE EMERGED

```
Problem with two separate systems:

  Raw Data → [Data Lake] → ETL → [Data Warehouse] → Analysts
                                        ↑
                                   This copy is expensive,
                                   introduces lag,
                                   and data gets out of sync

Lakehouse solution:

  Raw Data → [Lake Storage (S3)] ←→ [Query Engine]
                    ↑                      ↑
              Cheap storage         Fast SQL queries
              All formats           ACID transactions
              Schema evolution      Time travel (versioning)
```

### 🔄 WAREHOUSE COMPARISON

| Feature | Snowflake | BigQuery | Redshift | ClickHouse |
|---------|-----------|----------|----------|------------|
| Pricing model | Per-second compute | Per-query (bytes scanned) | Per-cluster hour | Self-hosted (free) or cloud |
| Best for | General analytics | Ad-hoc queries, GCP users | AWS-heavy shops | Real-time analytics |
| Scaling | Instant (virtual warehouses) | Automatic | Manual (resize cluster) | Manual sharding |
| Separation of storage/compute | Yes | Yes | Partial (RA3 nodes) | No (coupled) |
| Cost at scale | Can get expensive | Unpredictable with big scans | Predictable | Cheapest (self-hosted) |

### 🧪 EXPERIMENT 4.1: Build a Mini Data Lakehouse
```
Architecture:
  [Python Producers] → [S3-compatible storage (MinIO)] → [Query Layer]

Step 1: Set up MinIO locally (S3-compatible, free)
  → Create buckets: raw/, staging/, curated/

Step 2: Ingest raw data in multiple formats
  → raw/weather/2024-01-15/data.json
  → raw/taxi/2024-01-15/trips.csv
  → Notice: this is "partitioned by date" — a real pattern

Step 3: Transform raw → staging (Python/Spark)
  → Clean, validate, convert to Parquet
  → staging/weather/year=2024/month=01/day=15/data.parquet

Step 4: Build curated layer (analytical models)
  → Star schema: fact_trips, dim_zones, dim_time, dim_weather

Step 5: Query with DuckDB or Trino
  → Query Parquet files directly with SQL
  → "What's the average trip duration when temperature > 90°F?"

Step 6: Add Delta Lake or Apache Iceberg (table format)
  → Now you have ACID transactions on your lake
  → Time travel: query data as it was 3 days ago!

WHAT YOU'LL LEARN:
- Why Parquet > CSV (columnar, compressed, typed)
- Partitioning strategies (by date, by region, etc.)
- Medallion architecture (bronze → silver → gold layers)
- The real cost difference between storage and compute
```

### Key Concepts to Master

**OLTP vs OLAP:**
```
OLTP (Online Transaction Processing)
  → Your app's database
  → Single-row operations: "Update user #42's email"
  → Optimized for: writes, row lookups
  → Example: PostgreSQL running your web app

OLAP (Online Analytical Processing)
  → Your analytics warehouse
  → Bulk operations: "Average revenue per user per month for 2024"
  → Optimized for: reads, column scans, aggregations
  → Example: Snowflake, BigQuery

WHY TWO SYSTEMS?
Running analytics on your OLTP database will:
1. Slow down your app (long queries compete with user requests)
2. Lock tables (aggregations can block writes)
3. Be slow (row-oriented storage is bad for column scans)
```

**Normalization vs Denormalization:**
```
NORMALIZED (3NF — for OLTP):
  users: [id, name, email]
  orders: [id, user_id, total]
  → No data duplication
  → Writes are fast and consistent
  → Joins needed for queries

DENORMALIZED (Star Schema — for OLAP):
  fact_orders: [id, user_name, user_email, total, date, ...]
  → Data is duplicated
  → No joins needed (queries are fast)
  → Writes are complex (must update all copies)

WHY DENORMALIZE FOR ANALYTICS?
Joins are expensive at billion-row scale.
A denormalized table scans fewer blocks to answer a query.
```

---

# ═══════════════════════════════════════════
# PHASE 5: ORCHESTRATION (Weeks 19-22)
# ═══════════════════════════════════════════

## 5.1 Apache Airflow

### 📌 THE PROBLEM
You now have:
- A Python script to ingest API data
- A Spark job to transform it
- A SQL script to load it into the warehouse
- A quality check script

Who runs these? In what order? What if step 2 fails?
What about the job that needs to run every Monday at 6 AM?

### 🔧 THE SOLUTION: Workflow Orchestration

Airflow lets you define pipelines as code (DAGs — Directed Acyclic Graphs):

```python
# This is a real Airflow DAG (simplified)
with DAG("daily_weather_pipeline", schedule="0 6 * * *") as dag:

    ingest = PythonOperator(task_id="ingest_api", python_callable=fetch_weather)
    validate = PythonOperator(task_id="validate", python_callable=check_quality)
    transform = SparkSubmitOperator(task_id="transform", application="etl.py")
    load = PostgresOperator(task_id="load_warehouse", sql="load.sql")
    notify = SlackOperator(task_id="notify_team", message="Pipeline complete!")

    ingest >> validate >> transform >> load >> notify
    # This reads: ingest runs first, then validate, then transform, etc.
```

### 🤔 WHY AIRFLOW?
- **Pipelines as code** → Version controlled, reviewable, testable
- **Dependency management** → Task B waits for Task A
- **Retry logic** → Automatic retries with exponential backoff
- **Monitoring UI** → See which tasks failed, when, and why
- **Backfilling** → Run yesterday's pipeline today if it failed
- **Community** → 2000+ pre-built operators (AWS, GCP, Snowflake, etc.)

### 🔄 ALTERNATIVES

**Prefect**
- ✅ Better when: Python-native workflows, simpler setup, better local dev
- ❌ Worse when: Need massive scale, enterprise features
- 🤔 Think of it as: "Airflow but more Pythonic"

**Dagster**
- ✅ Better when: Software engineering-heavy teams, asset-based thinking
- ❌ Worse when: Simple scheduling needs, team already knows Airflow
- 🤔 Think of it as: "Airflow but focused on data assets, not tasks"

**Luigi (by Spotify)**
- ✅ Better when: Simple pipelines, learning concepts
- ❌ Worse when: Complex scheduling, monitoring, scaling
- 🤔 Think of it as: "Airflow's simpler predecessor"

**dbt (data build tool)**
- ✅ Better when: SQL transformations inside the warehouse
- ❌ Not a general orchestrator — specifically for SQL transforms
- 🤔 Often USED WITH Airflow: Airflow triggers dbt runs

### 🧪 EXPERIMENT 5.1: Orchestrate Your Entire Pipeline
```
Build an Airflow DAG that orchestrates everything from previous phases:

DAG: "end_to_end_weather_pipeline"
Schedule: Every 6 hours

Task 1: ingest_weather_api
  → Python: Fetch from OpenWeatherMap API
  → On failure: Retry 3 times with 5-min backoff

Task 2: ingest_air_quality_api
  → Python: Fetch AQI data
  → Runs IN PARALLEL with Task 1

Task 3: validate_data
  → Python: Check for nulls, valid ranges, freshness
  → Depends on: Task 1 AND Task 2
  → On failure: Alert Slack channel, mark pipeline as failed

Task 4: transform_data
  → PySpark: Join weather + AQI, calculate metrics
  → Depends on: Task 3

Task 5: load_to_warehouse
  → SQL: Insert into PostgreSQL analytical tables
  → Depends on: Task 4

Task 6: run_quality_checks
  → SQL: Verify row counts, check for duplicates
  → Depends on: Task 5

Task 7: update_dashboard
  → HTTP: Trigger Grafana refresh
  → Depends on: Task 6

EXPERIMENTS TO RUN:
- Kill Task 3 intentionally. Watch the retry logic.
- Backfill the last 7 days of data.
- Add a sensor: "Wait for the file to appear in S3 before processing"
- Add branching: "If weekend, skip the email notification"
```

### 🏢 REAL-WORLD: Airbnb (Where Airflow Was Born)

Airbnb created Airflow because they had 1000+ data pipelines running
on cron jobs. Problems:
- No visibility into failures
- No dependency management
- No retry logic
- No way to backfill historical data

Airflow solved all of these. They open-sourced it in 2015,
and it became an Apache top-level project. Today Airbnb runs
~15,000 DAGs with Airflow.

---

# ═══════════════════════════════════════════
# PHASE 6: CLOUD & INFRASTRUCTURE (Weeks 23-28)
# ═══════════════════════════════════════════

## 6.1 Docker — Containerization

### 📌 THE PROBLEM
"It works on my machine" — the most infamous phrase in software.

Your pipeline needs:
- Python 3.11 (but the server has 3.8)
- PostgreSQL client library (not installed on the server)
- Specific versions of pandas, pyspark, etc.
- Java runtime (for Spark)

### 🔧 THE SOLUTION
Docker packages your code + ALL dependencies into a container:

```dockerfile
# This is a real Dockerfile for a data pipeline
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY pipeline/ ./pipeline/
COPY config/ ./config/

CMD ["python", "pipeline/main.py"]
```

```
Without Docker:              With Docker:
┌─────────────────┐         ┌─────────────────────┐
│ Dev Machine     │         │ Container           │
│ Python 3.11    │         │ ┌─────────────────┐ │
│ pandas 2.0     │         │ │ Python 3.11     │ │
│ It works!      │         │ │ pandas 2.0      │ │
└────────┬────────┘         │ │ All dependencies│ │
         │ Deploy           │ │ Your code       │ │
         ▼                  │ └─────────────────┘ │
┌─────────────────┐         └─────────┬───────────┘
│ Server          │                   │ Runs identically
│ Python 3.8     │                   │ on ANY machine
│ pandas ???     │                   ▼
│ 💥 BREAKS      │         ┌─────────────────────┐
└─────────────────┘         │ Dev / Test / Prod   │
                            │ ✅ Same everywhere  │
                            └─────────────────────┘
```

### 🧪 EXPERIMENT 6.1: Containerize Everything
```
Step 1: Dockerize your weather pipeline
  → Create Dockerfile
  → Build and run locally

Step 2: Docker Compose for the full stack
  → docker-compose.yml with:
     - PostgreSQL
     - Kafka + Zookeeper
     - Your Python producer
     - Your Python consumer
     - Airflow (webserver + scheduler + worker)
     - Grafana
  → One command: docker-compose up
  → ENTIRE PLATFORM runs locally

Step 3: Experiment with resource limits
  → Limit a container to 256MB RAM. Watch it get killed.
  → This teaches you about resource planning.
```

## 6.2 Cloud Platforms (AWS Focus, Concepts Apply Everywhere)

### 🤔 AWS vs GCP vs Azure: Which to Learn?

| Factor | AWS | GCP | Azure |
|--------|-----|-----|-------|
| Market share | ~31% (largest) | ~12% | ~24% |
| Data engineering | Most job listings | Best for analytics (BigQuery) | Enterprise/Microsoft shops |
| Free tier | 12 months | $300 credits + always-free | 12 months + $200 |
| Learning curve | Steeper (more services) | Gentler | Medium |
| Key DE service | Redshift, Glue, EMR | BigQuery, Dataflow | Synapse, Data Factory |

**Recommendation**: Learn AWS (most jobs) OR GCP (best DX for data).
The concepts transfer — once you know one cloud, the others are just different UIs.

### 🧪 EXPERIMENT 6.2: Deploy to the Cloud
```
Migrate your local Docker Compose setup to the cloud:

Option A: AWS
  → S3 for data lake storage
  → RDS PostgreSQL for database
  → ECS/Fargate for running containers
  → MWAA for managed Airflow

Option B: GCP
  → GCS for data lake storage
  → Cloud SQL for database
  → Cloud Run for containers
  → Cloud Composer for managed Airflow

COST EXPERIMENT:
  → Set up billing alerts at $5, $10, $25
  → Run your pipeline for a week
  → Analyze the bill: what cost the most? Storage? Compute? Data transfer?
  → This teaches you cloud cost optimization — a HIGHLY valued skill
```

## 6.3 Kubernetes (K8s) — Container Orchestration

### 📌 THE PROBLEM
Docker runs ONE container. But you need:
- 5 instances of your consumer (for parallel processing)
- Auto-restart if one crashes
- Scale up during peak hours, scale down at night
- Rolling updates (deploy new version without downtime)

### 🤔 DO YOU NEED KUBERNETES?
```
Decision tree:

  Running < 5 containers?
    → Docker Compose is fine

  Running 5-20 containers on one team?
    → Consider ECS (AWS) or Cloud Run (GCP) first

  Running 20+ containers across teams?
    → Kubernetes makes sense

  Running at massive scale?
    → Kubernetes is probably already in place
```

Most data engineers don't need deep K8s expertise. But understanding
the CONCEPTS (pods, deployments, services, resource limits) is valuable
because your Airflow or Spark might run ON Kubernetes.

---

# ═══════════════════════════════════════════
# PHASE 7: STORAGE SYSTEMS (Weeks 29-31)
# ═══════════════════════════════════════════

## 7.1 File Formats — The Hidden Performance Lever

### 📌 THE PROBLEM
The file format you choose can make your queries 100x faster or slower.

### 🤔 FORMAT COMPARISON
```
CSV:
  ├── Human readable ✅
  ├── Universal ✅
  ├── No types (everything is string) ❌
  ├── No compression by default ❌
  ├── Must read entire file for any query ❌
  └── Size: 1 GB example

JSON:
  ├── Self-describing (has field names) ✅
  ├── Nested data support ✅
  ├── Verbose (field names repeated per row) ❌
  ├── Slow to parse ❌
  └── Size: 1.5 GB (same data as CSV)

Parquet:
  ├── Columnar (read only needed columns) ✅
  ├── Built-in compression (snappy, gzip) ✅
  ├── Typed (int, string, timestamp) ✅
  ├── Predicate pushdown (skip irrelevant data) ✅
  ├── Not human readable ❌
  └── Size: 0.15 GB (same data as CSV — 85% smaller!)

Avro:
  ├── Row-based (good for writes) ✅
  ├── Schema evolution support ✅
  ├── Compact binary format ✅
  ├── Great for Kafka messages ✅
  └── Size: 0.3 GB (same data)

ORC:
  ├── Similar to Parquet but Hive-ecosystem ✅
  ├── Better compression than Parquet in some cases ✅
  └── Less universal than Parquet ❌
```

### 🧪 EXPERIMENT 7.1: Format Showdown
```
Take 10GB of CSV data (NYC Taxi dataset).

Convert to: Parquet, Avro, ORC, JSON
Measure: File size, write time, read time, query time

Query: "Average fare where trip_distance > 5 AND passenger_count > 2"

You'll discover:
- Parquet is 5-10x smaller than CSV
- Parquet query is 50-100x faster (reads only needed columns)
- Avro writes faster (row-based is better for appending)
- JSON is the worst for analytics (but great for APIs)
```

### 🏢 REAL-WORLD: Why Netflix Chose Parquet + Iceberg
Netflix stores exabytes of data. They chose:
- Parquet for storage format (compression + columnar)
- Apache Iceberg for table format (ACID + schema evolution + time travel)
Together: 10x cost savings compared to their old Hive setup.

---

# ═══════════════════════════════════════════
# PHASE 8: CI/CD & AUTOMATION (Weeks 32-34)
# ═══════════════════════════════════════════

### 📌 THE PROBLEM
Data pipelines break. A LOT. Common causes:
- Source API changed its schema
- Someone pushed broken transformation code
- New data has unexpected nulls
- Dependency version conflict

### 🔧 THE SOLUTION: Test + Automate + Monitor

```
Code Push → [GitHub Actions] → Lint → Test → Build Docker → Deploy
                                  │
                                  ├── Unit tests: Does the transformation logic work?
                                  ├── Integration tests: Can it connect to the database?
                                  ├── Data quality tests: Are outputs valid?
                                  └── Contract tests: Did the API schema change?
```

### 🧪 EXPERIMENT 8.1: Build a CI/CD Pipeline for Your Data Pipeline
```
Step 1: Write tests
  → Unit test your transformation functions
  → Integration test: pipeline can read/write to test DB
  → Data quality: check for nulls, duplicates, valid ranges

Step 2: GitHub Actions workflow
  → On every push:
     1. Lint code (ruff/black)
     2. Run unit tests
     3. Build Docker image
     4. Run integration tests
     5. Push image to registry

Step 3: Terraform (Infrastructure as Code)
  → Define your cloud infrastructure in code
  → Version controlled, reviewable, repeatable
  → "terraform apply" creates everything

Step 4: Add data quality monitoring
  → Great Expectations or dbt tests
  → Alert when data doesn't meet expectations
```

---

# ═══════════════════════════════════════════
# PHASE 9: DASHBOARDING & VISUALIZATION (Weeks 35-36)
# ═══════════════════════════════════════════

### 🔄 TOOL COMPARISON

**Grafana**
- ✅ Best for: Time-series, real-time metrics, infrastructure monitoring
- 🏢 Standard for: DevOps dashboards, pipeline monitoring

**Tableau / PowerBI**
- ✅ Best for: Business analytics, executive dashboards, self-service BI
- 🏢 Standard for: Analyst-facing dashboards

**Apache Superset**
- ✅ Best for: SQL-native, open-source BI, connects to everything
- 🏢 Used by: Airbnb, Dropbox, Lyft

**Streamlit**
- ✅ Best for: Python developers, quick prototypes, data apps
- 🏢 Great for: Internal tools, ML model demos

**Jupyter**
- ✅ Best for: Exploration, documentation, sharing analysis
- ❌ Not for: Production dashboards

### 🧪 EXPERIMENT 9.1: Build Three Dashboards
```
Dashboard 1: Grafana (Operations)
  → Real-time pipeline health
  → Kafka consumer lag
  → API response times
  → Alert when pipeline fails

Dashboard 2: Streamlit (Analytics App)
  → Interactive city selector
  → Weather trends over time
  → Air quality forecasting
  → "What-if" scenario analysis

Dashboard 3: Superset or Metabase (Business)
  → Weekly summary reports
  → Compare cities side-by-side
  → Drill-down from region → city → station
```

---

# ═══════════════════════════════════════════
# PHASE 10: THE CAPSTONE — FULL PLATFORM (Weeks 37-40)
# ═══════════════════════════════════════════

### 🧪 THE FINAL BUILD

Bring everything together into a production-grade platform:

```
┌──────────────────── YOUR DATA PLATFORM ────────────────────┐
│                                                             │
│  DATA SOURCES          INGESTION         MESSAGING          │
│  ┌──────────┐         ┌─────────┐       ┌─────────┐       │
│  │ Weather  │──────►  │ Python  │──────►│  Kafka  │       │
│  │ API      │  HTTP   │ Producer│  Avro │  Topics │       │
│  └──────────┘         └─────────┘       └────┬────┘       │
│  ┌──────────┐         ┌─────────┐            │             │
│  │ AQI API  │──────►  │ Python  │────────────┤             │
│  └──────────┘         │ Producer│            │             │
│  ┌──────────┐         └─────────┘            │             │
│  │ CSV Feeds│─────────────────►──────────────┤             │
│  └──────────┘                                │             │
│                                              │             │
│  STREAM PROCESSING            BATCH PROCESSING             │
│  ┌─────────────┐            ┌──────────────┐              │
│  │ Kafka       │            │ Spark/Python │              │
│  │ Consumer    │            │ (Airflow     │              │
│  │ (Real-time) │            │  scheduled)  │              │
│  └──────┬──────┘            └──────┬───────┘              │
│         │                          │                       │
│  STORAGE                                                   │
│  ┌──────────────────────────────────────────┐             │
│  │  S3/MinIO Data Lake (Parquet + Iceberg)  │             │
│  │  ┌──────────┐ ┌───────────┐ ┌─────────┐ │             │
│  │  │  Bronze  │→│  Silver   │→│  Gold   │ │             │
│  │  │  (raw)   │ │ (cleaned) │ │(curated)│ │             │
│  │  └──────────┘ └───────────┘ └─────────┘ │             │
│  └──────────────────────────────────────────┘             │
│                                                             │
│  SERVING                    MONITORING                      │
│  ┌───────────┐             ┌────────────┐                  │
│  │PostgreSQL │             │  Grafana   │                  │
│  │(warehouse)│             │  (metrics) │                  │
│  └─────┬─────┘             └────────────┘                  │
│        │                                                    │
│  ┌─────┴──────┐  ┌──────────┐  ┌──────────┐              │
│  │ Streamlit  │  │ Superset │  │ Jupyter  │              │
│  │ (data app) │  │  (BI)    │  │(explore) │              │
│  └────────────┘  └──────────┘  └──────────┘              │
│                                                             │
│  ORCHESTRATION: Apache Airflow                              │
│  INFRA: Docker + Docker Compose (local) / Terraform (cloud)│
│  CI/CD: GitHub Actions                                      │
│  VERSION CONTROL: Git                                       │
└─────────────────────────────────────────────────────────────┘
```

---

# Resources & Datasets

## Free APIs
- OpenWeatherMap: weather data (free tier: 1000 calls/day)
- AQICN: Air quality data (free with API key)
- CoinGecko: Crypto prices (free, no key needed)
- NYC Open Data: Taxi, 311, crime data

## Free Practice Datasets
- NYC Taxi Trip Data (~50GB+ total)
- Google BigQuery Public Datasets (free to query up to 1TB/month)
- Kaggle Datasets (thousands of options)
- GitHub Archive (every public GitHub event)

## Books (Recommended Reading Order)
1. "Fundamentals of Data Engineering" — Joe Reis & Matt Housley
2. "Designing Data-Intensive Applications" — Martin Kleppmann
3. "The Data Warehouse Toolkit" — Ralph Kimball
4. "Streaming Systems" — Tyler Akidau

## Free Courses
- DataTalksClub Data Engineering Zoomcamp (YouTube, free, project-based)
- Apache Kafka 101 (Confluent, free)
- Airflow Official Tutorial (apache-airflow.readthedocs.io)
