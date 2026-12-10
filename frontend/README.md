# vitaDrop frontend

vitaDrop is a blood donor and emergency management frontend built with Next.js App Router, React, TypeScript, Tailwind CSS, Lucide, and reusable Radix-based components. The original vitaDrop artwork is included under `public/images`.

## Run on a Mac or PC

Install Node.js 22 or later. Open a terminal in this `frontend` directory.

```bash
npm ci
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

To run the production build locally:

```bash
npm run build
npm start
```

### Connected workspaces

The existing workspace designs now use authenticated FastAPI requests. No layout-preview flag is needed. Unauthenticated users are sent to /auth.

## Application routes

| Route              | Page                                     |
| ------------------ | ---------------------------------------- |
| `/`                | Landing                                  |
| `/auth`            | Login and donor or hospital registration |
| `/donor/dashboard` | Donor Dashboard                          |
| `/donor/profile`   | Donor Profile                            |
| `/donors/search`   | Find Compatible Donors                   |
| `/requests/new`    | Create Blood Request                     |
| `/requests`        | Requests Management                      |
| `/requests/[id]`   | Request Details and Tracking             |
| `/admin/dashboard` | Admin Dashboard                          |

## Backend integration

The frontend is connected to the existing vitaDrop FastAPI backend. See [connected setup](docs/CONNECTED_SETUP.md). From the project root run `docker compose up --build -d`, then open http://localhost:3000. Log in with an existing account; the private local root .env contains seed/demo password variables. Gemini keys remain backend-only.

## Docker

The frontend ships with a multi-stage Dockerfile. To build and run the standalone frontend:

```bash
docker build -t vitaflow-frontend .
docker run --rm -p 3000:3000 vitaflow-frontend
```

The root Docker Compose file now runs frontend, backend and PostgreSQL together. All three containers were verified healthy. Browser requests use localhost:8000; the database stays internal.

## Checks

```bash
npm run lint
npm run typecheck
npm run build
npx playwright install chromium
npm run test:browser
```

Set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to use a system Chromium. The browser suite checks the public interactions, protected redirects, and read-only workspace layouts at mobile, tablet, and desktop widths.

## Theme switching

Use the sun/moon button in the landing header, authentication header or portal top bar. Dark is the default even when the operating system prefers light. The choice is stored under `vitadrop-theme`, restored before the page paints, and synchronized across tabs. Light mode covers forms, cards, navigation, charts and chat.

Verified: 12 live browser checks covering default dark, both directions, persistence after reload/navigation/login/logout, cross-tab updates, portal colors and 390/768/1440-width layouts; no runtime errors. Production Docker build, lint and TypeScript passed. With dependencies and Chrome available, the live check runs from the repository root with `node frontend/tests/theme-toggle.cjs`.
