# SQL Server CDC to CockroachDB

Hands-on change data capture lab that mirrors SQL Server row-level changes into CockroachDB using Debezium, Redpanda/Kafka, and a Python consumer.

This project is designed as a practical SRE/data-platform demo: it runs fully locally with Docker Compose and proves snapshots, inserts, updates, deletes, and a 10,000-row load test end to end.

## Architecture

```text
SQL Server dbo.accounts
        |
        | SQL Server CDC
        v
Debezium SQL Server Connector
        |
        | Kafka topic: sqlserver.DemoDB.dbo.accounts
        v
Redpanda Kafka-compatible broker
        |
        v
Python mirror consumer
        |
        v
CockroachDB demo.accounts
```

## What This Demonstrates

- SQL Server CDC setup for a source table.
- Debezium SQL Server connector registration through Kafka Connect.
- Redpanda as a lightweight Kafka-compatible event bus.
- Python consumer that applies CDC events to CockroachDB.
- Handling of snapshot/read, create, update, and delete events.
- Startup resilience when the Kafka topic is not created yet.
- Local troubleshooting of connector TLS, topic availability, and rerunnable test scripts.
- A 10,000-row insert load test replicated into CockroachDB.

## Components

| Component | Container | Purpose |
|---|---|---|
| SQL Server | `cdc-sqlserver` | Source database with CDC enabled |
| Redpanda | `cdc-redpanda` | Kafka-compatible broker |
| Debezium Connect | `cdc-debezium-connect` | SQL Server CDC source connector |
| Mirror App | `cdc-mirror-app` | Python Kafka consumer that writes to CockroachDB |
| CockroachDB | `cdc-cockroach` | Target distributed SQL database |

## Prerequisites

- Docker Desktop or Docker Engine
- Docker Compose
- macOS, Linux, or a Docker-capable workstation

Apple Silicon note: SQL Server's Linux container is AMD64. This compose file uses `platform: linux/amd64` for SQL Server. It may run slower under emulation.

## Quick Start

From the repo root:

```bash
chmod +x scripts/*.sh
docker compose up -d --build
./scripts/init-sqlserver.sh
./scripts/register-connector.sh
```

In another terminal, watch the mirror consumer:

```bash
docker compose logs -f mirror-app
```

Run the basic CDC demo:

```bash
./scripts/demo-sqlserver-changes.sh
./scripts/query-cockroach.sh
```

## Expected Basic Demo Result

The SQL Server script inserts or updates Charlie, updates Bob, and deletes Alice. CockroachDB should contain:

```text
id=2 Bob Smith
id=3 Charlie Davis
```

Mirror logs should show events like:

```text
Mirrored R id=2 ...
Mirrored R id=3 ...
Mirrored U id=2 ...
Mirrored U id=3 ...
```

Debezium operation meanings:

```text
r = snapshot/read
c = create/insert
u = update
d = delete
```

## 5 Insert / 5 Update / 5 Delete Test

Run:

```bash
./scripts/demo-5-insert-update-delete.sh
```

This creates a fresh batch of 5 rows, updates those same 5 rows, then deletes them. Because the rows are deleted at the end, they should not remain in CockroachDB after the full batch finishes.

Verify through logs:

```bash
docker compose logs --tail=100 mirror-app
```

Expected pattern:

```text
5 Mirrored C events
5 Mirrored U events
5 Mirrored DELETE events
```

## 10,000 Row Insert Load Test

Run:

```bash
./scripts/demo-insert-10k.sh
```

Check CockroachDB row counts:

```bash
./scripts/query-cockroach-count.sh
```

Expected output after replication catches up:

```text
load_test_rows = 10000
```

In local validation, the pipeline replicated 10,000 inserted SQL Server rows into CockroachDB.

## Useful Commands

Show service, connector, and topic status:

```bash
./scripts/show-status.sh
```

Watch Debezium:

```bash
docker compose logs -f connect
```

Watch the mirror app:

```bash
docker compose logs -f mirror-app
```

Query SQL Server source:

```bash
docker exec -it cdc-sqlserver /opt/mssql-tools18/bin/sqlcmd \
  -S localhost -U sa -P 'Passw0rd!Passw0rd!' -C -d DemoDB \
  -Q "SELECT * FROM dbo.accounts ORDER BY id"
```

Query CockroachDB target:

```bash
./scripts/query-cockroach.sh
```

Query CockroachDB counts:

```bash
./scripts/query-cockroach-count.sh
```

Tear down the lab and remove volumes:

```bash
docker compose down -v
```

## Troubleshooting

### Debezium connector returns SQL Server TLS errors

For local Docker development, the connector config includes:

```json
"database.encrypt": "false",
"database.trustServerCertificate": "true"
```

This avoids SQL Server dev-certificate validation failures inside the Debezium container. Do not treat this as a production security pattern.

### Mirror app says the Kafka topic is missing

At startup, this is normal until Debezium creates the topic:

```text
Waiting for Kafka topic to be created: sqlserver.DemoDB.dbo.accounts
```

Once the connector starts publishing, the mirror app consumes normally.

### Connector is running but no task appears

Check Kafka Connect logs:

```bash
docker compose logs --tail=120 connect
```

Check connector status:

```bash
curl -s http://localhost:8083/connectors/sqlserver-accounts-source/status
```

## Security Note

This is a local lab. It uses development credentials, insecure CockroachDB mode, and relaxed SQL Server connector TLS settings. Do not use these settings in production.

## Interview Pitch

I built a local CDC pipeline that captures SQL Server row-level changes with Debezium, streams them through Redpanda/Kafka, and mirrors them into CockroachDB using a Python consumer. I tested snapshots, inserts, updates, deletes, a 5/5/5 mutation batch, and a 10,000-row load test end to end. The project demonstrates hands-on data platform reliability, CDC troubleshooting, event-driven migration patterns, and operational validation.
