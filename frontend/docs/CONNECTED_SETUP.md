# Connected frontend and backend

Run `docker compose up --build -d` from the repository root. Open http://localhost:3000. FastAPI is at http://localhost:8000/docs. PostgreSQL remains internal and its named volume is preserved.

The uploaded design and images are retained. Workspace layouts now render live authenticated data instead of preview-only placeholders. Login and donor/hospital registration submit the actual FastAPI schemas. Access tokens stay in memory, refresh tokens remain in HttpOnly backend cookies, and session restoration uses one shared refresh promise. Browser API calls use `http://localhost:8000/api/v1` (Docker build argument NEXT_PUBLIC_API_URL). Do not use the Docker `backend` hostname in browser URLs.

The nine existing pages are preserved. Donors can manage profiles and availability, see compatible requests, respond, and review history. Verified hospitals can search, create/manage requests, view progress/responses and confirm actual donations. Administrators can manage donor/hospital/user records and requests. Notifications and chat use authenticated backend APIs. Authorization remains enforced by FastAPI.

Gemini configuration is read only by the backend from the ignored root .env. AI_PROVIDER=gemini and AI_MODEL=gemini-3.5-flash-lite were selected after live account verification. No AI key is passed to the frontend build, runtime or browser. Provider failures retain the backend's local fallback, and the widget shows only the answer text.

Existing preview tests describe the formerly disconnected frontend and require updating for authenticated workflows. Integration verification results are recorded separately; no static mock users or records are used to bypass authentication.

## Actual verification (December 10, 2026)

- Docker production build: passed.
- ESLint: passed.
- TypeScript: passed.
- Frontend, backend and PostgreSQL: running and healthy.
- Browser checks using installed Chrome: 33 passed, no runtime errors. Tested donor/hospital/admin login/logout, unauthenticated redirects, cookie-based restoration, eight protected views at 390/768/1440 widths, no horizontal overflow, and a real Gemini response in the widget.
- Authenticated Gemini tool call: get_my_donor_profile returned authorized database information, mode=gemini.
- Screenshots: frontend/test-results/integration/ (ignored local test artifacts).
- Reproducible live check: from the project root, with frontend dependencies installed and system Chrome available, run `node frontend/tests/live-integration.cjs`. It uses configured development seed account passwords privately from root .env and requires the running services plus working Gemini credentials. It creates a chat conversation but does not edit existing donor/request records.

The previous static preview test suite is not a verification of the connected application. Browser mutation workflows (registration, editing, donation confirmation and admin changes) were not all repeated in this connection pass; these connect to the existing tested backend endpoints. The original uploaded artwork/branding was retained.
