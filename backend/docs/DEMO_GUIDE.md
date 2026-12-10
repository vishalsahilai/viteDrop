# Demo guide

## Start and seed

```sh
docker compose up --build -d
docker compose exec backend python seed.py
```

Local `.env` contains generated `SEED_ADMIN_PASSWORD` and `DEMO_PASSWORD`; read them privately in your editor. Demo seed requires `SEED_DEMO_DATA=true`. The script refuses production, does not run at startup and never resets existing records/passwords. It creates one administrator, three hospitals, 24 donors across all groups, first-time/unavailable donors, requests in all four statuses, responses, a confirmed donation, notifications and audit records.

| Account | Email | Password variable |
|---|---|---|
| Admin | admin@lifelink.example | SEED_ADMIN_PASSWORD |
| Verified hospital | hospital1@lifelink.example | DEMO_PASSWORD |
| Other verified hospital | hospital2@lifelink.example | DEMO_PASSWORD |
| Pending hospital | hospital3@lifelink.example | DEMO_PASSWORD |
| Available donor, A+ | donor1@lifelink.example | DEMO_PASSWORD |
| Unavailable donor | donor17@lifelink.example | DEMO_PASSWORD |

## Swagger walkthrough

1. Open `http://localhost:8000/docs`. Use POST /auth/login with the admin account. Copy `data.access_token` into Swagger's Authorize dialog as a Bearer token.
2. GET /admin/stats and GET /admin/hospitals. Verify hospital3 to demonstrate administrator controls and its notification. Log into hospital1 for the donation workflow.
3. Create a CRITICAL request with A+, one unit, Karachi, Gulshan-e-Iqbal and a fictional contact number. GET its matches. Exact A+ results rank ahead of compatible groups.
4. Log into donor1 and authorize with its access token. GET /donors/me/compatible-requests. POST /requests/{id}/respond with `{"response":"ACCEPTED"}`. Status becomes DONOR_FOUND, received units remain zero.
5. Log back into hospital1. GET request responses and copy the response ID. POST /requests/{id}/confirm-donation with that ID. One unit is recorded, request becomes FULFILLED, donor availability becomes false and last donation date updates.
6. Attempt another confirmation to show a 409 conflict. Log into hospital2 and show that accessing hospital1's request is forbidden.
7. Log in as donor1; show /donations/me and /notifications. Create a chat session and ask “What is my availability?” or ask the public assistant “Which groups are compatible with A+?”. The fallback uses real authorized records and deterministic compatibility.
8. Log in as admin again; stats reflect confirmed units and fulfilled requests. Audit logs record the transitions.

Accepted responses can change to DECLINED before confirmation, returning a request to OPEN if no commitments/donations remain. Cancel an active request through its dedicated cancellation endpoint. Closed request responses and edits are rejected.

## Automated demonstration

`make smoke` creates new uniquely named fictional donor/hospital accounts and runs the complete HTTP flow, including administrator verification and chatbot history. It retains the demo records so they can support persistence checks. Repeated runs create additional fictional smoke records; it never deletes unrelated records.

## Persistence demonstration

Record a request ID, then run `docker compose restart db backend`. Wait for readiness and retrieve the same request. A normal `docker compose down` followed by `docker compose up -d` must also retain the same records because PostgreSQL uses the named volume. Do not remove that volume.

For repeated manual demos choose a fresh donor or register a new fictional one: a confirmed donor is set unavailable and a seeded commitment may prevent a second acceptance. There is no reset command that deletes records.
