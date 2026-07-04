#!/usr/bin/env bash
set -euo pipefail

PASSWORD="Passw0rd!Passw0rd!"

if docker exec cdc-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$PASSWORD" -C -Q "SELECT 1" >/dev/null 2>&1; then
  SQLCMD="/opt/mssql-tools18/bin/sqlcmd -C"
else
  SQLCMD="/opt/mssql-tools/bin/sqlcmd"
fi

echo "Applying INSERT, UPDATE, DELETE in SQL Server..."
docker exec -i cdc-sqlserver $SQLCMD -S localhost -U sa -P "$PASSWORD" -d DemoDB -i /dev/stdin <<'SQL'
IF EXISTS (SELECT 1 FROM dbo.accounts WHERE id = 3)
BEGIN
    UPDATE dbo.accounts
    SET owner = N'Charlie Davis',
        balance = 777.77,
        status = N'ACTIVE',
        updated_at = SYSUTCDATETIME()
    WHERE id = 3;
END
ELSE
BEGIN
    INSERT INTO dbo.accounts (id, owner, balance, status)
    VALUES (3, N'Charlie Davis', 777.77, N'ACTIVE');
END;

UPDATE dbo.accounts
SET balance = 3100.25,
    status = N'REVIEW',
    updated_at = SYSUTCDATETIME()
WHERE id = 2;

DELETE FROM dbo.accounts
WHERE id = 1;

SELECT * FROM dbo.accounts ORDER BY id;
SQL

echo "Changes submitted. Watch mirror-app logs and query CockroachDB."
