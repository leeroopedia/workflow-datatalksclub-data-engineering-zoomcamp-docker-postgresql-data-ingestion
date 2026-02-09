#!/usr/bin/env bash
# Run the ingestion pipeline as a Docker container on the same network
# as the PostgreSQL service.
#
# Usage:
#   ./docker/docker-ingest.sh
#
# Prerequisites:
#   - docker/docker-compose.yaml services are running
#   - The taxi_ingest image has been built:
#       docker build -t taxi_ingest:v001 .

set -euo pipefail

echo "Running data ingestion for January 2021..."

docker run -it --rm \
  --network=docker_default \
  taxi_ingest:v001 \
  --year=2021 \
  --month=1 \
  --pg-user=root \
  --pg-pass=root \
  --pg-host=pgdatabase \
  --pg-port=5432 \
  --pg-db=ny_taxi \
  --chunksize=100000 \
  --target-table=yellow_taxi_trips
