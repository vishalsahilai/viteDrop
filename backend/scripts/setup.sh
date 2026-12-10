#!/bin/sh
# Run from the project root. Generate local configuration without host dependencies.
set -eu
if [ -f .env ]; then
    printf 'Existing .env preserved.\n'
    exit 0
fi
docker run --rm -i --user "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace python:3.12-slim python - <<'PY'
from pathlib import Path
import secrets

config = Path('.env.example').read_text()
config = config.replace('replace-with-random-password', secrets.token_urlsafe(24))
config = config.replace('replace-with-at-least-32-random-characters', secrets.token_urlsafe(48))
config = config.replace('SEED_ADMIN_PASSWORD=', 'SEED_ADMIN_PASSWORD=' + secrets.token_urlsafe(18))
config = config.replace('DEMO_PASSWORD=', 'DEMO_PASSWORD=' + secrets.token_urlsafe(18))
with open('.env', 'x') as output:
    output.write(config)
Path('.env').chmod(0o600)
print('Created private .env. Enable SEED_DEMO_DATA explicitly for fictional demonstrations.')
PY
