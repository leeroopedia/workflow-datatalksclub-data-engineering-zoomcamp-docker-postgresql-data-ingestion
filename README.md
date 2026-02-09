# Docker PostgreSQL Data Ingestion

> Containerized Python pipeline that downloads NYC taxi CSV data and bulk-loads it into PostgreSQL using pandas and SQLAlchemy.

## Overview

### What is this?

A reproducible data ingestion pipeline that downloads NYC yellow taxi trip data from a public source, reads it in memory-efficient chunks, and loads it into a PostgreSQL database running in Docker. The entire stack (database, admin UI, and ingestion script) runs in containers, so there is nothing to install beyond Docker.

### Why use this?

Setting up a local analytical database with real-world data usually requires manual downloads, schema design, and ad-hoc loading scripts. This pipeline automates the full process: it spins up PostgreSQL and pgAdmin with a single command, then downloads and loads millions of taxi trip records with proper types and progress tracking. Once loaded, the data is immediately available for SQL-based exploration.

### When to use this?

Use this workflow when you want to:

- Stand up a local PostgreSQL instance pre-loaded with NYC taxi data for SQL practice
- Learn the fundamentals of containerized data pipelines
- Prototype ETL patterns (chunked reading, schema creation, bulk inserts)
- Build a foundation for the DataTalksClub Data Engineering Zoomcamp exercises

**Example use cases:**
- Exploring trip patterns with SQL queries against millions of rows
- Benchmarking query performance on a realistic dataset
- Teaching data engineering concepts with a self-contained, runnable example

---

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.10+ (only needed if running outside Docker)

### 1. Start the database

```bash
docker compose -f docker/docker-compose.yaml up -d
```

This launches PostgreSQL on port `5432` and pgAdmin on port `8085`.

### 2. Run the ingestion pipeline

**Option A: Run with Python directly**

```bash
pip install -r requirements.txt
python scripts/ingest.py --year 2021 --month 1
```

**Option B: Run as a Docker container**

```bash
# Build the ingestion image
docker build -t taxi_ingest:v001 .

# Run on the same Docker network as PostgreSQL
docker run -it --rm \
  --network=docker_default \
  taxi_ingest:v001 \
  --year=2021 \
  --month=1 \
  --pg-host=pgdatabase \
  --target-table=yellow_taxi_trips
```

### 3. Query the data

Open pgAdmin at [http://localhost:8085](http://localhost:8085) (login: `admin@admin.com` / `root`), connect to the `ny_taxi` database, and run:

```sql
SELECT COUNT(*) FROM yellow_taxi_data;
```

---

## Project Structure

```
.
├── README.md
├── Dockerfile                  # Containerizes the ingestion script
├── requirements.txt            # Python dependencies
├── docker/
│   ├── docker-compose.yaml     # PostgreSQL + pgAdmin services
│   └── docker-ingest.sh        # Helper script for running the container
├── src/
│   ├── __init__.py
│   ├── db/
│   │   ├── __init__.py
│   │   └── connection.py       # SQLAlchemy engine factory
│   └── ingestion/
│       ├── __init__.py
│       ├── schema.py           # Column dtypes, date parsing config, URL builder
│       └── loader.py           # Chunked CSV reader and PostgreSQL writer
├── scripts/
│   └── ingest.py               # CLI entry point (Click-based)
└── tests/
    ├── __init__.py
    └── test_schema.py          # Unit tests for schema configuration
```

**Why this structure?** The pipeline follows a data-processing layout where concerns are separated by responsibility: `src/db/` handles database connectivity, `src/ingestion/` handles data reading and loading logic, and `scripts/` provides the CLI entry point. Docker configuration lives in `docker/` to keep the project root clean.

---

## Configuration

All parameters are passed via CLI flags. No config files are required.

### CLI Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--pg-user` | PostgreSQL user | `root` |
| `--pg-pass` | PostgreSQL password | `root` |
| `--pg-host` | PostgreSQL host | `localhost` |
| `--pg-port` | PostgreSQL port | `5432` |
| `--pg-db` | PostgreSQL database name | `ny_taxi` |
| `--year` | Data year to download | `2021` |
| `--month` | Data month to download (1-12) | `1` |
| `--target-table` | Destination table name | `yellow_taxi_data` |
| `--chunksize` | Rows per chunk for reading | `100000` |

View all options:

```bash
python scripts/ingest.py --help
```

---

## Detailed Usage

### Step-by-Step Guide

#### Step 1: Environment Setup

Start PostgreSQL and pgAdmin:

```bash
docker compose -f docker/docker-compose.yaml up -d
```

Verify the services are running:

```bash
docker compose -f docker/docker-compose.yaml ps
```

#### Step 2: Run Ingestion

The pipeline downloads the specified month of yellow taxi data and loads it into PostgreSQL:

```bash
python scripts/ingest.py --year 2021 --month 1 --chunksize 50000
```

The script:
1. Constructs the download URL for the requested year/month
2. Connects to PostgreSQL using the provided credentials
3. Streams the gzipped CSV in chunks (default 100k rows)
4. Creates the table schema from the first chunk
5. Appends all subsequent chunks with a progress bar

#### Step 3: Containerized Execution

To run the pipeline as a Docker container alongside the database:

```bash
# Build the image
docker build -t taxi_ingest:v001 .

# Run ingestion (use the container hostname for pg-host)
docker run -it --rm \
  --network=docker_default \
  taxi_ingest:v001 \
  --year=2021 \
  --month=1 \
  --pg-host=pgdatabase \
  --pg-port=5432 \
  --pg-db=ny_taxi \
  --target-table=yellow_taxi_trips
```

#### Step 4: Explore in pgAdmin

1. Open [http://localhost:8085](http://localhost:8085)
2. Login with `admin@admin.com` / `root`
3. Add server: Host=`pgdatabase`, Port=`5432`, User=`root`, Password=`root`, DB=`ny_taxi`
4. Run SQL queries against the loaded data

### Loading Multiple Months

```bash
for month in 1 2 3; do
  python scripts/ingest.py --year 2021 --month $month --target-table "yellow_taxi_2021_${month}"
done
```

---

## Development

### Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

### Teardown

Stop and remove all containers and volumes:

```bash
docker compose -f docker/docker-compose.yaml down -v
```

---

## References

- [DataTalksClub Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) - Source course material
- [NYC TLC Trip Record Data](https://github.com/DataTalksClub/nyc-tlc-data) - Data source
- [Docker Documentation](https://docs.docker.com)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [pandas read_csv documentation](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)

---

## License

This project is for educational purposes, based on the [DataTalksClub Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp).
