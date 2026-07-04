import json
import os
import time
from decimal import Decimal

import psycopg
from confluent_kafka import Consumer, KafkaError, KafkaException


KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:19092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "sqlserver.DemoDB.dbo.accounts")
COCKROACH_DSN = os.getenv("COCKROACH_DSN", "postgresql://root@localhost:26257/demo?sslmode=disable")


def connect_cockroach():
    while True:
        try:
            admin_conn = psycopg.connect(
                "postgresql://root@cockroach:26257/defaultdb?sslmode=disable",
                autocommit=True,
            )
            with admin_conn.cursor() as cur:
                cur.execute("CREATE DATABASE IF NOT EXISTS demo")
            admin_conn.close()

            conn = psycopg.connect(COCKROACH_DSN, autocommit=True)
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS accounts (
                        id INT PRIMARY KEY,
                        owner STRING NOT NULL,
                        balance DECIMAL(18,2) NOT NULL,
                        status STRING NOT NULL,
                        updated_at TIMESTAMPTZ NULL,
                        source_op STRING NOT NULL,
                        mirrored_at TIMESTAMPTZ NOT NULL DEFAULT now()
                    )
                    """
                )
            print("Connected to CockroachDB and ensured target table exists.")
            return conn
        except Exception as exc:
            print(f"Waiting for CockroachDB: {exc}")
            time.sleep(3)


def parse_event(raw):
    if raw is None:
        return None
    event = json.loads(raw)
    op = event.get("op")
    before = event.get("before")
    after = event.get("after")
    source = event.get("source", {})
    return {
        "op": op,
        "before": before,
        "after": after,
        "lsn": source.get("change_lsn") or source.get("commit_lsn"),
    }


def apply_event(conn, event):
    op = event["op"]
    before = event["before"]
    after = event["after"]

    if op in ("r", "c", "u") and after:
        row = after
        with conn.cursor() as cur:
            cur.execute(
                """
                UPSERT INTO accounts (id, owner, balance, status, updated_at, source_op, mirrored_at)
                VALUES (%s, %s, %s, %s, %s, %s, now())
                """,
                (
                    row["id"],
                    row["owner"],
                    Decimal(str(row["balance"])),
                    row["status"],
                    row.get("updated_at"),
                    op,
                ),
            )
        print(f"Mirrored {op.upper()} id={row['id']} owner={row['owner']} balance={row['balance']} status={row['status']}")
        return

    if op == "d" and before:
        row_id = before["id"]
        with conn.cursor() as cur:
            cur.execute("DELETE FROM accounts WHERE id = %s", (row_id,))
        print(f"Mirrored DELETE id={row_id}")
        return

    print(f"Ignored event op={op}: {event}")


def main():
    conn = connect_cockroach()
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
            "group.id": "cockroach-mirror-app",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": True,
        }
    )
    consumer.subscribe([KAFKA_TOPIC])
    print(f"Listening for Debezium events on topic: {KAFKA_TOPIC}")

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError.UNKNOWN_TOPIC_OR_PART:
                    print(f"Waiting for Kafka topic to be created: {KAFKA_TOPIC}")
                    time.sleep(3)
                    continue
                raise KafkaException(msg.error())
            event = parse_event(msg.value())
            if event:
                apply_event(conn, event)
    finally:
        consumer.close()
        conn.close()


if __name__ == "__main__":
    main()
