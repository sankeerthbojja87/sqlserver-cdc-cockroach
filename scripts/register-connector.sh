#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONNECT_URL="http://localhost:8083"

echo "Waiting for Kafka Connect..."
for i in {1..60}; do
  if curl -fsS "$CONNECT_URL/connectors" >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

echo "Registering Debezium SQL Server connector..."
response="$(curl -sS -w '\n%{http_code}' -X POST \
  -H "Content-Type: application/json" \
  --data @"$ROOT_DIR/connectors/sqlserver-accounts-source.json" \
  "$CONNECT_URL/connectors")"
body="$(printf '%s' "$response" | sed '$d')"
status="$(printf '%s' "$response" | tail -n 1)"

if [[ "$status" != "201" ]]; then
    echo
    echo "Connector registration returned HTTP $status:"
    echo "$body"
    echo
    echo "Connector may already exist. Current status:"
    curl -fsS "$CONNECT_URL/connectors/sqlserver-accounts-source/status" || true
    echo
fi

echo
echo "Connector status:"
curl -fsS "$CONNECT_URL/connectors/sqlserver-accounts-source/status"
echo
