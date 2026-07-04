#!/usr/bin/env bash
set -euo pipefail

echo "=== Containers ==="
docker compose ps

echo
echo "=== Kafka Connect connectors ==="
curl -fsS http://localhost:8083/connectors || true

echo
echo
echo "=== SQL Server connector status ==="
curl -fsS http://localhost:8083/connectors/sqlserver-accounts-source/status || true

echo
echo
echo "=== Redpanda topics ==="
docker exec cdc-redpanda rpk topic list || true
