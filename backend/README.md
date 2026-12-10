# Backend development

Run every command from the project root through Docker Compose. The image uses a non-root application user; local source is mounted at `/app` and Uvicorn reloads changes.

## Modules

Endpoints validate Pydantic inputs and call focused domain services. Services enforce role and resource ownership, perform transactional queries, emit notifications and audit records. Generic repositories provide lookup/locking and pagination. Models define PostgreSQL constraints and relationships. `database.get_db` commits on success and rolls back on failure. Refresh reuse revocation intentionally commits before raising 401.

Chatbot tools reuse the same services; model-selected arguments cannot select an acting user. Read-only tool definitions are filtered by actor scope and checked again on execution.

## Workflow

```sh
docker compose up --build -d
docker compose exec backend alembic upgrade head
docker compose exec backend python seed.py
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .
```

Create new migrations with `docker compose exec backend alembic revision --autogenerate -m 'Describe change'`, review the generated DDL, then upgrade. Do not replace migrations with `create_all`. `alembic check` detects model/schema drift. Production deployments should apply migrations as a single release task and run the Dockerfile command without reload or source bind mounts.

## Authentication and AI

See [authentication](docs/AUTHENTICATION.md) for tokens, cookies and permissions and [chatbot](docs/CHATBOT.md) for provider configuration, mocks and fallback behavior.

## Backup and restore

`make backup` writes a PostgreSQL custom-format dump under ignored `backups/` with restrictive permissions. `make restore FILE=backups/file.dump DATABASE=lifelink_restored` creates a new database and restores without overwriting development records. The destination name must be alphanumeric/underscore; creation fails if it already exists. Validate restoration before choosing a database for application use. No volume removal is needed.
