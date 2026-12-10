.PHONY: up down restart logs status migrate seed test lint format smoke backup restore pgadmin shell
up:
	docker compose up --build -d
down:
	docker compose down
restart:
	docker compose restart backend
logs:
	docker compose logs -f backend
status:
	docker compose ps
migrate:
	docker compose exec backend alembic upgrade head
seed:
	docker compose exec backend python seed.py
test:
	docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
lint:
	docker compose exec backend ruff check .
	docker compose exec backend ruff format --check .
format:
	docker compose exec backend ruff check . --fix
	docker compose exec backend ruff format .
smoke:
	docker compose exec backend python scripts/smoke_test.py
backup:
	sh backend/scripts/backup.sh
restore:
	sh backend/scripts/restore.sh "$(FILE)" "$(DATABASE)"
pgadmin:
	docker compose --profile tools up -d pgadmin
shell:
	docker compose exec backend sh

.PHONY: setup build ps smoke-test docs
setup:
	sh backend/scripts/setup.sh
build:
	docker compose build
ps: status
smoke-test: smoke
docs:
	docker compose exec backend python scripts/export_docs.py
