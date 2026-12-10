#!/bin/sh
set -eu
python scripts/wait-for-db.py
if [ "${RUN_MIGRATIONS:-false}" = true ]; then alembic upgrade head; fi
exec "$@"
