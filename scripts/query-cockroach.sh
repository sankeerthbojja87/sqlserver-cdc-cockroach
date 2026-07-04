#!/usr/bin/env bash
set -euo pipefail

docker exec -it cdc-cockroach ./cockroach sql --insecure --database=demo --execute "
SELECT id, owner, balance, status, source_op, mirrored_at
FROM accounts
ORDER BY id;
"
