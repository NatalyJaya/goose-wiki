#!/bin/sh
set -eu

export ADMIN_EMAIL="$WIKI_ADMIN_EMAIL"
export ADMIN_PASS="$WIKI_ADMIN_PASSWORD"
export WIKI_PORT="${PORT:-3000}"
export WIKI_BASE_URL="http://127.0.0.1:$WIKI_PORT"

# Keep the original Wiki.js image entrypoint and let its process bind the HTTP port.
node --no-experimental-webstorage backend &
wiki_pid=$!
trap 'kill "$wiki_pid" 2>/dev/null || true' EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

attempt=0
while ! curl --silent --fail --max-time 5 "$WIKI_BASE_URL/_api/sites/current" >/dev/null; do
    if ! kill -0 "$wiki_pid" 2>/dev/null; then
        wait "$wiki_pid"
        exit 1
    fi
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 120 ]; then
        echo 'Wiki.js no arrancó a tiempo.' >&2
        exit 1
    fi
    sleep 2
done

python3 /app/sync-content.py
wait "$wiki_pid"
