"""Tests for the ingestion schema configuration."""

from src.ingestion.schema import (
    YELLOW_TAXI_DTYPES,
    YELLOW_TAXI_PARSE_DATES,
    build_source_url,
)


def test_dtype_mapping_has_expected_columns():
    assert "VendorID" in YELLOW_TAXI_DTYPES
    assert "total_amount" in YELLOW_TAXI_DTYPES
    assert len(YELLOW_TAXI_DTYPES) == 16


def test_parse_dates_contains_datetime_columns():
    assert "tpep_pickup_datetime" in YELLOW_TAXI_PARSE_DATES
    assert "tpep_dropoff_datetime" in YELLOW_TAXI_PARSE_DATES
    assert len(YELLOW_TAXI_PARSE_DATES) == 2


def test_build_source_url_format():
    url = build_source_url(2021, 1)
    assert "yellow_tripdata_2021-01.csv.gz" in url
    assert url.startswith("https://")


def test_build_source_url_zero_pads_month():
    url = build_source_url(2020, 3)
    assert "2020-03" in url

    url = build_source_url(2021, 12)
    assert "2021-12" in url
