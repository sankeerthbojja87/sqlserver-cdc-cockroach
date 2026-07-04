#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SQL_FILE="$ROOT_DIR/sqlserver/init.sql"
PASSWORD="Passw0rd!Passw0rd!"

echo "Waiting for SQL Server to accept connections..."
for i in {1..60}; do
  if docker exec cdc-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$PASSWORD" -C -Q "SELECT 1" >/dev/null 2>&1; then
    SQLCMD="/opt/mssql-tools18/bin/sqlcmd -C"
    break
  fi
  if docker exec cdc-sqlserver /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P "$PASSWORD" -Q "SELECT 1" >/dev/null 2>&1; then
    SQLCMD="/opt/mssql-tools/bin/sqlcmd"
    break
  fi
  sleep 3
done

if [[ -z "${SQLCMD:-}" ]]; then
  echo "SQL Server did not become ready in time."
  exit 1
fi

echo "Initializing DemoDB, dbo.accounts, and CDC..."
docker exec -i cdc-sqlserver $SQLCMD -S localhost -U sa -P "$PASSWORD" -i /dev/stdin < "$SQL_FILE"
echo "SQL Server source is ready."
