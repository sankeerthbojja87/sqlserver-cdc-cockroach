IF DB_ID('DemoDB') IS NULL
BEGIN
    CREATE DATABASE DemoDB;
END;
GO

USE DemoDB;
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = 'accounts' AND schema_id = SCHEMA_ID('dbo'))
BEGIN
    CREATE TABLE dbo.accounts
    (
        id INT NOT NULL PRIMARY KEY,
        owner NVARCHAR(100) NOT NULL,
        balance DECIMAL(18,2) NOT NULL,
        status NVARCHAR(30) NOT NULL,
        updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
    );
END;
GO

IF NOT EXISTS (SELECT 1 FROM sys.databases WHERE name = 'DemoDB' AND is_cdc_enabled = 1)
BEGIN
    EXEC sys.sp_cdc_enable_db;
END;
GO

IF NOT EXISTS (
    SELECT 1
    FROM cdc.change_tables
    WHERE source_object_id = OBJECT_ID('dbo.accounts')
)
BEGIN
    EXEC sys.sp_cdc_enable_table
        @source_schema = N'dbo',
        @source_name = N'accounts',
        @role_name = NULL,
        @supports_net_changes = 0;
END;
GO

MERGE dbo.accounts AS target
USING (VALUES
    (1, N'Alice Johnson', CAST(1000.00 AS DECIMAL(18,2)), N'ACTIVE'),
    (2, N'Bob Smith', CAST(2500.00 AS DECIMAL(18,2)), N'ACTIVE')
) AS source(id, owner, balance, status)
ON target.id = source.id
WHEN MATCHED THEN
    UPDATE SET owner = source.owner, balance = source.balance, status = source.status, updated_at = SYSUTCDATETIME()
WHEN NOT MATCHED THEN
    INSERT (id, owner, balance, status) VALUES (source.id, source.owner, source.balance, source.status);
GO

SELECT * FROM dbo.accounts;
GO
