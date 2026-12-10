# Troubleshooting

| Symptom | Action |
|---|---|
| Docker socket/daemon unavailable | Launch Docker Desktop and wait for `docker info` to succeed. |
| Port 8000 occupied | Stop the conflicting app or set BACKEND_PORT in .env and recreate backend. |
| PostgreSQL connection refused | Check `docker compose ps`, then `docker compose logs db`; wait for health. Backend host must be db. |
| Existing-volume password mismatch | Changing POSTGRES_PASSWORD does not change an existing database role password. Restore the existing configured password or rotate the role deliberately. Keep the volume. |
| Migration failure | Read `docker compose logs backend`, check `alembic current`/`heads`, and inspect migration DDL. Fix the cause; do not reset data. |
| Invalid settings | Check .env values, JSON CORS syntax and required secret length. Production requires secure cookies, no debug and no demo seed. |
| Import/startup failure | Rebuild with `docker compose up --build -d`; dependencies are image-installed and source is mounted at /app. |
| 401 | Login again, pass Bearer token, check expiration/account status. Rotated refresh tokens cannot be reused. |
| 403 hospital requests/search | Administrator must verify the hospital. Changing hospital identity/address resets verification. |
| 403 request details | Hospital ownership and donor compatibility are enforced. Check the authenticated account. |
| CORS/cookie failure | Use exact localhost:3000 origin, withCredentials and matching hostname. Do not mix localhost and 127.0.0.1 in browser URLs. |
| 409 confirmation | Donation already recorded, response declined, request closed or required units reached. Read current progress. |
| Chat uses fallback | Expected without provider keys/model. Check AI_PROVIDER, model account access and network. Application remains usable. |
| Missing AI keys | Leave AI_PROVIDER=none for local fallback. Never expose keys to Next.js. |
| 429 | Wait one minute; login and chat share an in-process source-IP limit. |
| Tests refuse to run | Use the isolated test Compose file. Test safety guards reject the development database. |

Use `docker compose logs --tail=100 backend` and `docker compose logs --tail=100 db`. Logs exclude authentication bodies, tokens and query strings. Do not paste `.env` or database dumps into public issues.
