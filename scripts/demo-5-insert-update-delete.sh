#!/usr/bin/env bash
set -euo pipefail

PASSWORD="Passw0rd!Passw0rd!"

if docker exec cdc-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$PASSWORD" -C -Q "SELECT 1" >/dev/null 2>&1; then
  SQLCMD="/opt/mssql-tools18/bin/sqlcmd -C"
else
  SQLCMD="/opt/mssql-tools/bin/sqlcmd"
fi

echo "Applying 5 INSERTs, 5 UPDATEs, and 5 DELETEs in SQL Server..."
docker exec -i cdc-sqlserver $SQLCMD -S localhost -U sa -P "$PASSWORD" -d DemoDB -i /dev/stdin <<'SQL'
DECLARE @base INT = DATEDIFF(SECOND, '2026-01-01', SYSUTCDATETIME());

PRINT CONCAT('CDC batch id base: ', @base);

INSERT INTO dbo.accounts (id, owner, balance, status)
VALUES
    (@base + 1, N'Batch User 1', 101.00, N'ACTIVE'),
    (@base + 2, N'Batch User 2', 102.00, N'ACTIVE'),
    (@base + 3, N'Batch User 3', 103.00, N'ACTIVE'),
    (@base + 4, N'Batch User 4', 104.00, N'ACTIVE'),
    (@base + 5, N'Batch User 5', 105.00, N'ACTIVE');

UPDATE dbo.accounts
SET balance = balance + 50.00,
    status = N'REVIEW',
    updated_at = SYSUTCDATETIME()
WHERE id BETWEEN @base + 1 AND @base + 5;

DELETE FROM dbo.accounts
WHERE id BETWEEN @base + 1 AND @base + 5;

SELECT id, owner, balance, status, updated_at
FROM dbo.accounts
ORDER BY id;
SQL

echo "Batch changes submitted. Watch mirror-app logs for 5 C, 5 U, and 5 DELETE events."
