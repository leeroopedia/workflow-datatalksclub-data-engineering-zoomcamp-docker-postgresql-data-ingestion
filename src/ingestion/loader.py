"""Chunked CSV-to-PostgreSQL loader.

Reads a remote (or local) CSV file in chunks using pandas iterator mode
and writes each chunk to a PostgreSQL table via SQLAlchemy. The first chunk
creates the table schema, and subsequent chunks append rows.
"""

import logging
from typing import Dict, List, Optional

import pandas as pd
from sqlalchemy.engine import Engine
from tqdm.auto import tqdm

logger = logging.getLogger(__name__)


def ingest_csv_to_postgres(
    url: str,
    engine: Engine,
    target_table: str,
    dtype: Dict[str, str],
    parse_dates: List[str],
    chunksize: int = 100_000,
) -> int:
    """Read a CSV file in chunks and load it into a PostgreSQL table.

    The first chunk replaces the table (creating the schema), and all
    subsequent chunks are appended. Progress is displayed via tqdm.

    Args:
        url: URL or file path to the CSV (supports .csv.gz).
        engine: SQLAlchemy engine connected to the target database.
        target_table: Name of the destination PostgreSQL table.
        dtype: Column dtype mapping for pandas.read_csv.
        parse_dates: List of column names to parse as datetimes.
        chunksize: Number of rows per chunk.

    Returns:
        Total number of rows ingested.
    """
    logger.info("Reading CSV from: %s", url)
    logger.info("Target table: %s | Chunk size: %d", target_table, chunksize)

    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize,
    )

    total_rows = 0
    first = True

    for df_chunk in tqdm(df_iter, desc="Ingesting chunks"):
        if first:
            # Create table schema from column definitions
            df_chunk.head(0).to_sql(
                name=target_table,
                con=engine,
                if_exists="replace",
            )
            first = False

        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists="append",
        )

        chunk_rows = len(df_chunk)
        total_rows += chunk_rows
        logger.debug("Loaded chunk: %d rows (total: %d)", chunk_rows, total_rows)

    logger.info("Ingestion complete. Total rows loaded: %d", total_rows)
    return total_rows
