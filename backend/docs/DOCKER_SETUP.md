# Docker setup

Use Docker Desktop with Docker Compose v2 on macOS. Images `python:3.12-slim` and `postgres:16-alpine` support ARM64 and AMD64; no architecture is forced. Actual execution in this checkout uses Apple Silicon. Intel execution has not been performed here.

## Services and network

| Service | Network address | Host exposure | Storage |
|---|---|---|---|
| backend | backend:8000 | 127.0.0.1:8000 | source bind mount |
| db | db:5432 | none | lifelink_postgres_data |
| pgadmin (tools profile) | pgadmin:80 | 127.0.0.1:5050 | optional UI configuration is ephemeral |

The default network is dedicated to this Compose project. Database credentials use a dedicated named user rather than the `postgres` default user. In this development image that bootstrap user is the cluster owner; a hardened deployment should separate migration-owner and runtime roles.

PostgreSQL 16 data is mounted at `/var/lib/postgresql/data`. Normal shutdown and rebuild preserve the named volume. No startup script deletes/reinitializes existing records. Application data, sessions and notifications all live in PostgreSQL.

Startup waits for PostgreSQL, checks connectivity, applies Alembic migrations in development and starts Uvicorn. The database has a `pg_isready` health check; the backend probes `/health/ready`. `RUN_MIGRATIONS=false` disables automatic upgrades for a controlled release workflow.

## Commands

For a fresh checkout, `make setup` generates a private .env using the official Python Docker image without host Python packages. Existing configuration is preserved. `make build`, `make ps` and `make smoke-test` are also available.

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
docker compose logs -f backend
docker compose exec backend alembic upgrade head
docker compose exec backend python seed.py
docker compose restart backend
docker compose --profile tools up -d pgadmin
docker compose down
```

For pgAdmin register server hostname `db`, port `5432`, maintenance database from `POSTGRES_DB`, username/password from `.env`. Backend PostgreSQL connections use `db`, never container-local `localhost`.

## Configuration reference

| Variable | Behavior |
|---|---|
| APP_NAME / APP_VERSION | API title/version, defaults vitaDrop/1.0.0 |
| APP_ENV / DEBUG | development, test or production; production disallows debug/demo seed |
| API_V1_PREFIX | API prefix, default /api/v1 |
| BACKEND_PORT | local host port, default 8000 |
| POSTGRES_HOST | set to db by Compose; test-db in tests |
| POSTGRES_DB / POSTGRES_USER / POSTGRES_PASSWORD | PostgreSQL bootstrap and app connection settings |
| DATABASE_URL | optional full SQLAlchemy URL; normally leave unset |
| SECRET_KEY | required JWT signing secret, minimum 32 characters |
| ACCESS_TOKEN_EXPIRE_MINUTES | 1–120, default 30 |
| REFRESH_TOKEN_EXPIRE_DAYS | 1–90, default 7 |
| FRONTEND_URL | documented frontend address, default localhost:3000 |
| CORS_ORIGINS | JSON array of explicit browser origins; wildcard rejected |
| COOKIE_SECURE / COOKIE_SAMESITE | refresh-cookie settings, false/lax for localhost |
| AI_PROVIDER / AI_MODEL | none, openai or gemini; model is account-configured |
| OPENAI_API_KEY / GEMINI_API_KEY | backend-only credentials, optional |
| CHATBOT_ENABLED | allow/disable assistant endpoints |
| CHATBOT_MAX_HISTORY | provider history 1–100 messages, default 20 |
| CHATBOT_MAX_TOKENS | output budget 100–4000, default 1000 |
| CHATBOT_TIMEOUT_SECONDS | per provider HTTP request timeout 1–60, default 30 |
| CHATBOT_MAX_TOOL_CALLS | total per assistant answer, 1–10, default 5 |
| SEED_ADMIN_EMAIL / SEED_ADMIN_PASSWORD | explicit admin seed identity; password required |
| SEED_DEMO_DATA / DEMO_PASSWORD | opt-in fictional dataset and development password |
| PGADMIN_DEFAULT_EMAIL / PGADMIN_DEFAULT_PASSWORD | optional tools-profile login |
| LOG_LEVEL | application log level, default INFO |
| RUN_MIGRATIONS | container entrypoint setting, set true in development Compose |

SQLAlchemy constructs credential URLs with `URL.create`, preserving special characters safely. If `DATABASE_URL` is provided directly, URL-encode its credentials yourself. Do not share rendered `docker compose config` output containing secrets; use `--quiet` for validation.

## Backup and persistence

`make backup` invokes `pg_dump -Fc` inside the database container. `make restore FILE=... DATABASE=lifelink_restored` restores into a new database. Backups contain private records; keep them protected. A restart or ordinary `docker compose down`/`up` retains data. Never remove the named volume as a troubleshooting shortcut.
