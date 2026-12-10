# vitaDrop

vitaDrop is a full-stack blood donor and emergency request coordination application. It includes donor, hospital, and administrator portals, matching and donation tracking, notifications, and an optional AI chatbot. The interface defaults to a dark theme, supports a light theme, and uses animated dashboards and charts.

## Quick start

### Requirements

- Git and Docker Desktop (or Docker Engine with Docker Compose v2), with Docker running.
- Available local ports **3000** (frontend) and **8000** (backend). Optional pgAdmin uses **5050**.
- Internet access for the first image and dependency downloads.
- `make` is optional; equivalent Docker commands are provided below. Host Python, Node.js, and PostgreSQL are not required for the Docker setup.

```sh
git clone https://github.com/vishalsahilai/viteDrop.git
cd viteDrop
sh backend/scripts/setup.sh
```

The setup script generates a private root `.env` containing random database, JWT, administrator, and demo passwords. It preserves an existing `.env`. Open that file in your editor and set `SEED_DEMO_DATA=true` if you want fictional donor, hospital, and request records. Keep it `false` if you only want the administrator account.

```sh
docker compose up --build -d
docker compose ps
# Run after the backend is healthy:
docker compose exec backend python seed.py
```

The first build can take several minutes. The backend waits for PostgreSQL and applies Alembic migrations automatically before starting. Seeding is an explicit command; startup does not create demo records.

| Service | Address |
| --- | --- |
| Frontend | http://localhost:3000 |
| FastAPI Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI JSON | http://localhost:8000/openapi.json |
| Readiness | http://localhost:8000/health/ready |
| API base | http://localhost:8000/api/v1 |

Use **localhost consistently** for the frontend and API so refresh-cookie behavior is predictable.

### Stop and start again

```sh
docker compose down
# Start existing containers/images again:
docker compose up -d
# Rebuild after frontend source or dependency changes:
docker compose up --build -d
```

Database records persist in the named Docker volume `lifelink_postgres_data`. `docker compose down` preserves it; adding `-v` deletes the database volume. The backend has a source bind mount and reloads Python changes. The frontend container serves a built application and requires a rebuild for source changes.

## Accounts and portal walkthrough

The password values are in your private root `.env`; this repository does not provide shared real passwords.

| Role | Seed email | Password setting |
| --- | --- | --- |
| Administrator | `admin@lifelink.example` | `SEED_ADMIN_PASSWORD` |
| Verified hospital | `hospital1@lifelink.example` | `DEMO_PASSWORD` |
| Another verified hospital | `hospital2@lifelink.example` | `DEMO_PASSWORD` |
| Pending hospital | `hospital3@lifelink.example` | `DEMO_PASSWORD` |
| Donor | `donor1@lifelink.example` through `donor24@lifelink.example` | `DEMO_PASSWORD` |

The administrator email can be changed with `SEED_ADMIN_EMAIL`. Hospital and donor demo accounts require `SEED_DEMO_DATA=true`. The seed is additive and repeatable: it does not reset existing passwords or erase records. Changing an environment password after seeding does not change an existing account's password.

The main seed supplies 24 donors across all eight blood groups, three hospitals, and requests in different states, plus example responses, a donation, notifications, and audit records. Availability and request state can change as you use the app.

For additional fictional records in the administrator portal:

```sh
docker compose exec backend python scripts/seed_admin_demo.py
```

This adds eight donors, three hospitals, and four requests with related records. Its accounts use `portal-donor-1@lifelink.example` through `portal-donor-8@lifelink.example` and `portal-hospital-1@lifelink.example` through `portal-hospital-3@lifelink.example`, with `DEMO_PASSWORD`. Repeating it does not duplicate its records.

### Hospital verification and requesting blood

1. Register a hospital account and complete its hospital profile.
2. Sign in as the administrator, open **Admin dashboard → hospitals**, find the hospital, and use the verification action to approve it.
3. Sign back in as the hospital. The profile should show **VERIFIED**.
4. Open **Create request**, enter blood group, units, location, urgency, contact, and notes, then submit.
5. Review matching donors and their responses. Confirm a donation when it actually takes place; the confirmed units drive request progress.

Donors complete their profiles, set availability, review matching requests, and accept or decline. An accepted response is a commitment, not a confirmed donation. Backend permissions enforce role and ownership checks independently of the interface.

## Features

- Email/password registration and login, Argon2 password hashes, JWT access tokens, and rotating HttpOnly refresh cookies.
- Donor profiles, availability, location filters, blood group compatibility, and matching.
- Hospital profiles and administrator verification.
- Emergency requests with urgency and `OPEN`, `DONOR_FOUND`, `FULFILLED`, and `CANCELLED` states.
- Donor responses, confirmed donations, unit progress, and donation history.
- Administrator donor, hospital, request, and user management; statistics, blood group charts, and request distribution.
- Persistent notifications, audit records, and chatbot conversations.
- Dark/light theme switching, responsive layouts, page entrance animations, and accessible reduced-motion handling.
- Optional Gemini or OpenAI chatbot with short answers and a local knowledge fallback. The chatbot reads authorized information; changes use the application forms.

## Technology and architecture

| Layer | Technology |
| --- | --- |
| Frontend | Next.js App Router, React, TypeScript, Tailwind CSS |
| Client state and forms | TanStack Query, Zustand, Axios, React Hook Form, Zod |
| Interface | Framer Motion, Recharts, Lucide, Radix UI, React Markdown |
| Backend | Python 3.12, FastAPI, Pydantic 2 |
| Data | PostgreSQL 16, SQLAlchemy 2, Psycopg 3, Alembic |
| Authentication | JWT bearer access tokens, Argon2, refresh-cookie rotation |
| Tests and quality | Pytest, Ruff, ESLint, TypeScript, Playwright |
| Runtime | Docker Compose, Node.js 22 frontend image |

Browser requests go to the FastAPI `/api/v1` routes. Endpoint modules validate input and resolve authenticated dependencies; services apply domain rules and transaction boundaries; repositories perform reusable retrieval; SQLAlchemy models map to PostgreSQL. Pydantic schemas define the API contracts. Authorization is enforced in the backend rather than entrusted to browser state.

Access tokens are held in client memory. Axios sends credentials for refresh cookies and retries through a shared refresh operation. Only the theme preference is stored in localStorage. AI provider credentials stay in the backend.

PostgreSQL transactions and row locks protect conflicting commitments, duplicate donation confirmation, and overfilling a request. Matching uses deterministic red-cell ABO/Rh compatibility and donor eligibility/availability filters.

## Repository structure and responsibilities

```text
.
├── README.md                     Complete setup and project guide
├── LICENSE                       MIT license
├── .env.example                  Safe root environment template
├── .gitignore                    Secrets, caches, backups, and build exclusions
├── Makefile                      Common operational commands
├── docker-compose.yml            Frontend, API, PostgreSQL, optional pgAdmin
├── docker-compose.test.yml       Isolated test PostgreSQL and test runner
├── backend/
│   ├── Dockerfile                Python image and non-root application runtime
│   ├── .dockerignore             Files excluded from the backend build context
│   ├── .env.example              Backend configuration template
│   ├── requirements.txt          Direct Python dependency requirements
│   ├── requirements.lock         Pinned dependencies used by Docker
│   ├── pyproject.toml            Ruff and Python test configuration
│   ├── alembic.ini               Migration configuration
│   ├── seed.py                   Administrator and opt-in fictional demo seed
│   ├── app/
│   │   ├── main.py               FastAPI application, middleware, error handling
│   │   ├── database.py           Engine, sessions, database dependencies
│   │   ├── dependencies.py       Authentication and reusable request dependencies
│   │   ├── exceptions.py         Domain/API exception definitions
│   │   ├── core/                 Settings, security, permissions, logging, constants
│   │   ├── models/               SQLAlchemy tables and relationships
│   │   ├── schemas/              Domain input/output schemas and contract exports
│   │   ├── repositories/         Shared queries, retrieval, and pagination
│   │   ├── services/             Auth, profiles, requests, matching, donations, admin
│   │   ├── api/v1/router.py      Versioned router composition
│   │   ├── api/v1/endpoints/     Auth, users, donors, hospitals, requests, matching,
│   │   │                        donations, notifications, chatbot, admin, health
│   │   ├── chatbot/
│   │   │   ├── assistant.py      Conversation/provider/tool orchestration
│   │   │   ├── prompts.py        Reply instructions and trusted role context
│   │   │   ├── tools.py          Authorized read-only application tools
│   │   │   ├── tool_registry.py  Tool schemas and dispatch
│   │   │   ├── providers/        Gemini, OpenAI, and common provider interface
│   │   │   ├── knowledge/        Local Markdown application and blood group guidance
│   │   │   └── ...               Guardrails, history, context, loading, fallback
│   │   └── utils/                Compatibility, dates, validation, response helpers
│   ├── alembic/
│   │   ├── env.py                Migration environment
│   │   └── versions/             Versioned schema migrations
│   ├── scripts/                  Setup, entrypoint, DB wait, seed, smoke, backup,
│   │                            restore, persistence checks, documentation export
│   ├── tests/                    Unit and PostgreSQL integration tests
│   └── docs/                     Detailed architecture/API/operations references
└── frontend/
    ├── Dockerfile                Multi-stage standalone Next.js image
    ├── package.json              Frontend dependencies and commands
    ├── package-lock.json         Reproducible npm dependency resolution
    ├── next.config.ts            Next.js standalone output configuration
    ├── tsconfig.json             TypeScript settings and path aliases
    ├── eslint.config.mjs         Frontend lint configuration
    ├── postcss.config.mjs        Tailwind/PostCSS configuration
    ├── playwright.config.ts      Browser test configuration
    ├── .env.example              Public API base URL template
    ├── AGENTS.md                 Repository instructions for coding assistants
    ├── scripts/prepare-standalone.mjs  Copies public/static assets into standalone
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx        Root layout, metadata, pre-paint theme initialization
    │   │   ├── page.tsx          Public landing page
    │   │   ├── globals.css       Shared styles
    │   │   ├── portal.css        Portal layouts and components
    │   │   ├── theme.css         Dark/light color overrides
    │   │   ├── auth/             Login and donor/hospital registration
    │   │   └── (protected)/      Donor, request, search, and administrator routes
    │   ├── components/
    │   │   ├── live-workspace.tsx  Connected portal screens and actions
    │   │   ├── workspace.tsx     Shared route wrapper
    │   │   ├── portal-widgets.tsx  Charts, counters, compatibility, progress
    │   │   ├── auth-form.tsx     API-connected authentication forms
    │   │   ├── theme-toggle.tsx  Persistent theme switch
    │   │   ├── page-entrance.tsx  Entrance animation wrapper
    │   │   ├── brand.tsx         vitaDrop wordmark and droplet
    │   │   ├── public-nav.tsx    Public navigation
    │   │   └── ui/               Shared UI primitives
    │   └── lib/api.ts            API client, session state, refresh and error handling
    ├── public/images/            Branding and landing/auth artwork
    ├── tests/                    Browser specifications and live regression scripts
    └── docs/                     Integration, design, testing, and image references
```

Python packages include `__init__.py` files for imports. Models, schemas, repositories, and services are organized by domain: for example, hospital behavior belongs in `hospital_service.py`, hospital contracts in `schemas/hospital.py`, and HTTP routes in `endpoints/hospitals.py`. `schemas/contracts.py` re-exports domain contracts. Add schema changes through a new Alembic migration rather than changing the database manually.

The database has eleven application tables: `users`, `donors`, `hospitals`, `blood_requests`, `donor_responses`, `donations`, `notifications`, `chat_sessions`, `chat_messages`, `audit_logs`, and `refresh_tokens`. Alembic maintains its own version table. The internal `lifelink` database, volume, network, migration, and demo-email names are retained for compatibility; the displayed product name is **vitaDrop**.

### Frontend routes

| Route | Purpose |
| --- | --- |
| `/` | Public landing page |
| `/auth` | Login and registration |
| `/donor/dashboard` | Donor summary, availability, matching requests |
| `/donor/profile` | Donor profile editing |
| `/donors/search` | Donor search and compatibility |
| `/requests` | Blood request list and hospital profile |
| `/requests/new` | Emergency request form and preview |
| `/requests/[id]` | Request details, responses, donations, progress |
| `/admin/dashboard` | Administrator overview and management tabs |

## Environment configuration

Use the root `.env` for Docker Compose and the backend. `.env.example` contains placeholders; use the setup script or replace them before starting. Never commit `.env`, provider keys, database dumps, or real account passwords.

| Setting | Purpose |
| --- | --- |
| `APP_NAME`, `APP_ENV`, `DEBUG` | Display name and runtime mode; development is the local default |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Database identity and secret |
| `POSTGRES_HOST` | `db` inside Compose; set by Compose automatically |
| `DATABASE_URL` | Optional full `postgresql+psycopg://` connection override |
| `SECRET_KEY` | JWT signing secret, at least 32 characters |
| `FRONTEND_URL`, `CORS_ORIGINS` | Browser URL and explicit JSON origin allowlist |
| `COOKIE_SECURE`, `COOKIE_SAMESITE` | Local HTTP: `false` and `lax`; HTTPS deployments need secure cookies |
| `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS` | Access and refresh lifetimes; defaults 30 minutes and 7 days |
| `SEED_ADMIN_EMAIL`, `SEED_ADMIN_PASSWORD` | Explicit administrator seed credentials |
| `SEED_DEMO_DATA`, `DEMO_PASSWORD` | Opt-in fictional data and its account password |
| `BACKEND_PORT` | Host API port; default 8000 |
| `AI_PROVIDER`, `AI_MODEL` | `none`, `gemini`, or `openai`, and provider model identifier |
| `GEMINI_API_KEY`, `OPENAI_API_KEY` | Backend-only provider credentials |
| `CHATBOT_ENABLED` | Enable/disable chatbot endpoints |
| `CHATBOT_MAX_HISTORY`, `CHATBOT_MAX_TOKENS` | Conversation history and provider generation limits |
| `CHATBOT_TIMEOUT_SECONDS`, `CHATBOT_MAX_TOOL_CALLS` | Provider timeout and bounded tool calls |
| `PGADMIN_DEFAULT_EMAIL`, `PGADMIN_DEFAULT_PASSWORD` | Optional pgAdmin login |
| `LOG_LEVEL` | Backend logging verbosity |

`NEXT_PUBLIC_API_URL` is a **public frontend build setting**, not a secret. Compose currently sets it to `http://localhost:8000/api/v1`. If you change the API port or deploy elsewhere, update the frontend build argument in `docker-compose.yml`, align the backend CORS/frontend settings, and rebuild the frontend. A runtime environment change alone does not change an already-built browser bundle.

After editing backend environment settings, recreate the container:

```sh
docker compose up -d --force-recreate backend
```

### AI chatbot setup

No provider is required: `AI_PROVIDER=none` uses the local fallback. For Gemini, edit the private root `.env`:

```dotenv
AI_PROVIDER=gemini
AI_MODEL=your-available-gemini-model-id
GEMINI_API_KEY=your-private-key
```

Use a model available to your provider account. For OpenAI, use `AI_PROVIDER=openai`, an available `AI_MODEL`, and `OPENAI_API_KEY`. Recreate the backend after changes. Keys must never be placed in `NEXT_PUBLIC_*` variables or frontend files. Provider errors fall back to local guidance; a response alone does not prove that the external provider succeeded.

The chatbot is prompted to keep ordinary replies to one to three sentences. The interface shows conversational answers without provider badges or an “Authorized results” section. Trusted role context comes from the authenticated account, and tools retain backend permission checks.

## Local frontend development

Docker is the simplest full-stack path. For hot-reloading frontend work, keep the database and backend in Docker, stop the frontend container, and use Node.js 22 or newer locally:

```sh
docker compose up -d db backend
docker compose stop frontend
cd frontend
cp .env.example .env.local
npm ci
npm run dev
```

Open http://localhost:3000. Keep the public API URL at `http://localhost:8000/api/v1` unless you have intentionally changed the backend endpoint. To exercise the standalone production build locally:

```sh
npm run build
npm start
```

The build script copies static/public assets into `.next/standalone`. Avoid running development and production servers on the same port.

## Common commands

Run these from the repository root unless otherwise stated.

| Command | Action |
| --- | --- |
| `make setup` | Generate private local configuration without overwriting an existing file |
| `make up` / `make build` | Build and start the stack / build images only |
| `make down` | Stop and remove containers while preserving data |
| `make status` or `make ps` | Show service status |
| `make restart` | Restart the backend using its current container environment |
| `make logs` | Follow backend logs |
| `make migrate` | Apply database migrations |
| `make seed` | Seed administrator and optional demo records |
| `make test` | Run backend tests against an isolated test database |
| `make lint` / `make format` | Check / fix backend Ruff rules and formatting |
| `make smoke` | Run an end-to-end API demonstration with fictional records |
| `make backup` | Write a private PostgreSQL dump under `backups/` |
| `make restore FILE=backups/example.dump DATABASE=lifelink_restored` | Restore into a new database |
| `make pgadmin` | Start the optional database UI |
| `make shell` | Open a backend shell |
| `make docs` | Export backend API documentation |

Without Make, use `docker compose exec backend ...` for Python/Alembic commands. For all service logs, use `docker compose logs -f`; for frontend logs, use `docker compose logs -f frontend`.

## Testing and validation

### Backend

```sh
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
# Quality checks on the running development backend:
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .
```

The test stack uses a separate PostgreSQL service, isolated network, and temporary database storage. Its test fixtures validate the actual connection target before clearing test tables. Do not point these fixtures at development or production data.

Tests cover authentication, permissions, donors, hospitals, requests, matching, compatibility, donations, notifications, administration, chatbot behavior, and health. The last recorded backend verification passed **97 tests**; see `backend/docs/VERIFICATION.md` for verification context.

The smoke workflow creates fictional accounts and records in the running development database:

```sh
docker compose exec backend python scripts/smoke_test.py
```

It is a demonstration with persistent effects, not an isolated test. A configured external AI provider can incur provider usage.

### Frontend

```sh
cd frontend
npm ci
npm run lint
npm run typecheck
npm run build
```

Live regression scripts are in `frontend/tests/live-integration.cjs`, `interactive-redesign.cjs`, and `theme-toggle.cjs`. Inspect their prerequisites before running: they expect the connected local stack, seeded credentials from the private root `.env`, installed browser dependencies, and the configured Chrome executable. They are development scripts rather than portable CI jobs and may create demonstration records or conversations.

`npm run test:browser` invokes the supplied Playwright suite. The older preview-oriented `frontend.spec.ts` and its preview-server configuration have not been fully revalidated against the connected application; do not treat that command as a guaranteed passing connected end-to-end suite.

## Database operations

```sh
# Apply committed migrations:
docker compose exec backend alembic upgrade head
# After making a deliberate model change, generate and inspect a migration:
docker compose exec backend alembic revision --autogenerate -m "describe schema change"
# Back up:
sh backend/scripts/backup.sh
# Restore to a NEW database, preserving the current application database:
sh backend/scripts/restore.sh backups/your-backup.dump lifelink_restored
```

Backups are ignored by Git and created with restrictive permissions. The restore script creates the destination first and does not overwrite an existing database. It does not switch the running application to the restored database; configure that separately if desired.

For pgAdmin, run `make pgadmin`, open http://localhost:5050, and sign in with the pgAdmin settings from `.env`. Register a server using host **db**, port **5432**, and the PostgreSQL credentials from `.env`. PostgreSQL is available on the Compose network and is not published on the host by default.

## Troubleshooting

| Symptom | Check or fix |
| --- | --- |
| Docker commands fail | Start Docker Desktop and check `docker info` |
| Missing configuration | Run `sh backend/scripts/setup.sh`; preserve your existing secrets |
| Port already in use | Stop the conflicting service or change published ports and matching browser/API settings |
| Backend remains unhealthy | Inspect `docker compose logs backend db`; check credentials and migration output |
| Database password changed but login fails | The existing volume retains its original database password; restore the matching configuration or deliberately rotate the DB credential |
| Portal has no demo data | Enable `SEED_DEMO_DATA=true`, recreate backend, then run `python seed.py` inside it |
| Seed account cannot log in | Use the password from when that account was first seeded; repeated seeds do not reset it |
| Hospital cannot create requests | Complete its profile and approve it through the administrator hospital tab |
| Browser API/CORS errors | Check `NEXT_PUBLIC_API_URL`, backend port, explicit CORS origins, and consistent localhost usage |
| Login works but session restoration fails | Check cookie domain/site, credentialed requests, and secure-cookie settings for HTTP versus HTTPS |
| Frontend changes do not appear | Rebuild the frontend container or use the local development server |
| AI gives fallback answers | Check provider/model/key configuration and backend logs; keep key values private |
| Images missing in standalone output | Run the complete `npm run build` script, including `prepare-standalone.mjs` |

This Compose file is configured for local development: loopback port bindings, backend source mounting/reload, and HTTP cookie defaults. An internet deployment needs HTTPS, appropriate cookie/CORS settings, external secret management, backups, and a production runtime configuration. Production settings reject debug mode, demo seeding, and insecure cookies.

## Maintaining the project

- Keep endpoint modules focused on HTTP handling and put domain rules in services.
- Keep request/response contracts in the matching schema module and database changes in migrations.
- Add permission checks on the server for every new operation; hiding a button is insufficient.
- Reuse shared portal widgets, theme variables, API/session handling, and the central brand component.
- Commit lockfiles when changing dependencies. Keep generated `.next`, `node_modules`, caches, local environments, and dumps out of Git.
- Run the relevant checks above before publishing a change.

Additional references live in `backend/docs/` (architecture, schema, API, authentication, matching, AI, Docker, tests, demo, troubleshooting) and `frontend/docs/` (connected setup, interactive redesign, testing, image requirements). This README contains the complete primary startup and maintenance path.

## License

Released under the [MIT License](LICENSE), copyright © 2026 vishalsahilai. You may use, copy, modify, merge, publish, distribute, sublicense, and sell copies, provided the copyright and permission notice are included as required by the license. Software is supplied without warranty.

Blood group compatibility here supports coordination and education. Actual donation eligibility and transfusion decisions require hospital screening and laboratory crossmatching.
