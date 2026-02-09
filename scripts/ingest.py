#!/usr/bin/env python3
"""Ingest NYC yellow taxi trip data into a PostgreSQL database.

Downloads gzipped CSV data from the DataTalksClub NYC-TLC releases,
reads it in chunks with pandas, and bulk-loads it into PostgreSQL.

Usage:
    python scripts/ingest.py --help
    python scripts/ingest.py --year 2021 --month 1
    python scripts/ingest.py --pg-host pgdatabase --pg-user root --pg-pass root
"""

import logging
import sys
from pathlib import Path

import click

# Ensure the project root is on sys.path so `src` is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.db.connection import PostgresConfig, create_pg_engine
from src.ingestion.loader import ingest_csv_to_postgres
from src.ingestion.schema import (
    YELLOW_TAXI_DTYPES,
    YELLOW_TAXI_PARSE_DATES,
    build_source_url,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@click.command()
@click.option("--pg-user", default="root", help="PostgreSQL user.")
@click.option("--pg-pass", default="root", help="PostgreSQL password.")
@click.option("--pg-host", default="localhost", help="PostgreSQL host.")
@click.option("--pg-port", default=5432, type=int, help="PostgreSQL port.")
@click.option("--pg-db", default="ny_taxi", help="PostgreSQL database name.")
@click.option("--year", default=2021, type=int, help="Data year (e.g. 2021).")
@click.option("--month", default=1, type=int, help="Data month (1-12).")
@click.option("--target-table", default="yellow_taxi_data", help="Destination table name.")
@click.option("--chunksize", default=100000, type=int, help="Rows per chunk.")
def main(
    pg_user: str,
    pg_pass: str,
    pg_host: str,
    pg_port: int,
    pg_db: str,
    year: int,
    month: int,
    target_table: str,
    chunksize: int,
) -> None:
    """Ingest NYC taxi data into PostgreSQL database."""
    logger.info("Starting NYC Taxi Data Ingestion Pipeline")

    # Build source URL
    url = build_source_url(year, month)
    logger.info("Data source: %s", url)

    # Connect to PostgreSQL
    pg_config = PostgresConfig(
        user=pg_user,
        password=pg_pass,
        host=pg_host,
        port=pg_port,
        database=pg_db,
    )
    engine = create_pg_engine(pg_config)

    # Run ingestion
    total_rows = ingest_csv_to_postgres(
        url=url,
        engine=engine,
        target_table=target_table,
        dtype=YELLOW_TAXI_DTYPES,
        parse_dates=YELLOW_TAXI_PARSE_DATES,
        chunksize=chunksize,
    )

    logger.info("Pipeline complete. %d rows loaded into '%s'.", total_rows, target_table)


if __name__ == "__main__":
    main()
