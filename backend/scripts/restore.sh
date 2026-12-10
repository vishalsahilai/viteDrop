#!/bin/sh
# Restores into an explicitly named NEW database; never cleans or overwrites the app DB.
set -eu
file=${1:?Usage: restore.sh backup.dump new_database_name}
restore_db=${2:?Supply a new database name}
case "$restore_db" in
  ''|*[!a-zA-Z0-9_]*) printf 'Use an alphanumeric database name\n' >&2; exit 1 ;;
esac
docker compose exec -T db sh -c 'createdb -U "$POSTGRES_USER" "$1"' sh "$restore_db"
docker compose exec -T db sh -c 'pg_restore --exit-on-error --no-owner -U "$POSTGRES_USER" -d "$1"' sh "$restore_db" < "$file"
printf 'Restored into new database %s\n' "$restore_db"
