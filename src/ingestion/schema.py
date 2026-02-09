"""Column dtype and parse configuration for NYC Yellow Taxi trip data.

Defines the pandas dtype mapping and date parsing columns used when reading
CSV data from the NYC TLC dataset. These schemas ensure correct type handling
for nullable integer fields and proper datetime parsing.
"""

from typing import Dict, List

# Column dtype mapping for yellow taxi CSV data.
# Uses nullable Int64 for integer columns that may contain NaN values.
YELLOW_TAXI_DTYPES: Dict[str, str] = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64",
}

# Columns to parse as datetime during CSV read.
YELLOW_TAXI_PARSE_DATES: List[str] = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
]


def build_source_url(year: int, month: int) -> str:
    """Construct the download URL for a given year and month of yellow taxi data.

    Args:
        year: Data year (e.g. 2021).
        month: Data month (1-12).

    Returns:
        Full URL to the gzipped CSV file on GitHub.
    """
    base = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow"
    return f"{base}/yellow_tripdata_{year}-{month:02d}.csv.gz"
