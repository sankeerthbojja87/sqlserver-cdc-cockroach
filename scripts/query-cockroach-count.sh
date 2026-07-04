#!/usr/bin/env bash
set -euo pipefail

docker exec -it cdc-cockroach ./cockroach sql --insecure --database=demo --execute "
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (WHERE owner LIKE 'Load User %') AS load_test_rows,
    MIN(id) FILTER (WHERE owner LIKE 'Load User %') AS load_test_min_id,
    MAX(id) FILTER (WHERE owner LIKE 'Load User %') AS load_test_max_id
FROM accounts;
"
