#!/usr/bin/env bash
set -euo pipefail

PASSWORD="Passw0rd!Passw0rd!"

if docker exec cdc-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$PASSWORD" -C -Q "SELECT 1" >/dev/null 2>&1; then
  SQLCMD="/opt/mssql-tools18/bin/sqlcmd -C"
else
  SQLCMD="/opt/mssql-tools/bin/sqlcmd"
fi

echo "Inserting 10,000 rows into SQL Server..."
docker exec -i cdc-sqlserver $SQLCMD -S localhost -U sa -P "$PASSWORD" -d DemoDB -i /dev/stdin <<'SQL'
DECLARE @base INT = (SELECT ISNULL(MAX(id), 0) + 10000 FROM dbo.accounts);

PRINT CONCAT('10k insert id range: ', @base + 1, ' - ', @base + 10000);

;WITH n AS
(
    SELECT TOP (10000)
        ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS rn
    FROM sys.all_objects a
    CROSS JOIN sys.all_objects b
)
INSERT INTO dbo.accounts (id, owner, balance, status)
SELECT
    @base + rn,
    CONCAT(N'Load User ', rn),
    CAST(100.00 + rn AS DECIMAL(18,2)),
    N'ACTIVE'
FROM n;

SELECT COUNT(*) AS inserted_rows
FROM dbo.accounts
WHERE id BETWEEN @base + 1 AND @base + 10000;
SQL

echo "10,000 inserts submitted. Watch mirror-app logs and query CockroachDB row count."
