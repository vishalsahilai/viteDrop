#!/bin/sh
# Run from the repository root. No passwords are passed through shell arguments.
set -eu
umask 077
mkdir -p backups
file="backups/lifelink-$(date -u +%Y%m%dT%H%M%SZ).dump"
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$file"
printf 'Backup written to %s\n' "$file"
