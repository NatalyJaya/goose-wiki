#!/usr/bin/env bash
set -euo pipefail

base_url=${1:-http://127.0.0.1:8080}
for attempt in {1..60}; do
    if curl --silent --fail --max-time 5 "$base_url/_api/sites/current" | python3 -c 'import json, sys; assert json.load(sys.stdin)["id"]' 2>/dev/null; then
        printf 'API disponible en %s/_api\n' "$base_url"
        exit 0
    fi
    sleep 2
done

printf 'ERROR: La API no respondió en %s/_api/sites/current\n' "$base_url" >&2
exit 1
