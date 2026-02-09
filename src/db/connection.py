"""Database connection factory for PostgreSQL via SQLAlchemy.

Creates SQLAlchemy engine instances configured for the PostgreSQL + psycopg
driver stack used throughout the pipeline.
"""

import logging
from dataclasses import dataclass

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


@dataclass
class PostgresConfig:
    """PostgreSQL connection parameters."""

    user: str = "root"
    password: str = "root"
    host: str = "localhost"
    port: int = 5432
    database: str = "ny_taxi"

    @property
    def connection_url(self) -> str:
        """Build the SQLAlchemy connection URL."""
        return (
            f"postgresql+psycopg://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
        )


def create_pg_engine(config: PostgresConfig) -> Engine:
    """Create a SQLAlchemy engine connected to PostgreSQL.

    Args:
        config: PostgreSQL connection parameters.

    Returns:
        A configured SQLAlchemy Engine instance.

    Raises:
        sqlalchemy.exc.OperationalError: If the database is unreachable.
    """
    logger.info(
        "Connecting to PostgreSQL at %s:%d/%s as user '%s'",
        config.host,
        config.port,
        config.database,
        config.user,
    )
    engine = create_engine(config.connection_url)
    logger.info("Database engine created successfully")
    return engine
