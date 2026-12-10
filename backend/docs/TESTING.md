# Testing

## Isolation and commands

```sh
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
```

Tests run against PostgreSQL `lifelink_test` on `test-db` in a separate internal network with tmpfs storage. The test configuration never joins the development database network or volume. A fixture additionally checks APP_ENV, hostname and database name before truncating only that test database. HTTP tests exercise real request commits and rollbacks, rather than replacing PostgreSQL with SQLite. Alembic migrations run before the test suite.

`make lint` runs Ruff lint and format checks inside Docker. `make smoke` targets the running development HTTP server, creates new fictional records, and retains them. It requires the configured seeded administrator and DEMO_PASSWORD.

## Coverage

- All 64 ABO/Rh donor-recipient pairs against an independent antigen-set oracle.
- Registration, duplicate email, JWT expiration/type, inactive accounts, refresh rotation/reuse, password changes, logout, origin protections and rate limiting.
- Profile ownership, availability, null/empty fields, phone validation and future donation dates.
- Hospital pending state, verification, re-verification on identity changes and unauthorized search.
- Matching ranks, case-insensitive locations, exact/compatible modes, unavailable/inactive exclusions and empty collections.
- Request validation, urgency ordering, response acceptance/withdrawal, conflicts, incompatible groups and cancellation.
- Actual donation progress, immutable confirmed responses, duplicate confirmation and concurrent overfill prevention.
- Admin statistics, last-admin protection, deactivation and audit events.
- Notification ownership, unread/read/delete behavior.
- Chat session ownership/history, fallback compatibility, tool permissions and redaction.
- HTTP-mocked provider adapters, OpenAI tool orchestration, Gemini part/signature preservation and failure fallback.
- Health, Swagger, ReDoc, generated OpenAPI and authentication scheme.

## Actual results

See [verification report](VERIFICATION.md) for the final executed test totals, lint, migrations, seed idempotency, HTTP smoke and restart evidence. The final integration run passed 95 tests with zero failures/skips and one upstream Starlette/AnyIO deprecation warning. Live AI requests are not included without valid provider credentials.

## Limits

This suite checks contest application behavior. It is not a clinical validation, a penetration test, a privacy compliance audit or a production load benchmark. In-process rate limiting is single-process. External providers are mock-verified; Intel image execution and a public HTTPS deployment require separate environment verification.
