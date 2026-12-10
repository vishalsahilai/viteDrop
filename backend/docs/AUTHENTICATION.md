# Authentication and authorization

## Registration and login

`POST /api/v1/auth/register/donor` creates one DONOR user and donor profile atomically. Hospital registration creates a HOSPITAL user with PENDING verification. Public registration never accepts a role. Administrator creation is restricted to the explicit seed command and configured environment password.

Emails are validated and normalized to lowercase. Passwords require 8–1024 characters and are Argon2 hashed. Login accepts JSON `{ "email": "...", "password": "..." }` and returns `data.access_token`, `token_type`, `expires_in` and `user`. Refresh tokens never appear in JSON.

Use `Authorization: Bearer <access_token>` for protected requests. JWT HS256 signature, expiration, issued-at, subject UUID and `type=access` are verified. Default lifetime is 30 minutes. The database user must remain active.

## Refresh cookies

The server issues a random opaque refresh token in an HttpOnly cookie named `refresh_token`, scoped to `/api/v1/auth`. PostgreSQL stores only SHA-256 hashes, family IDs, expiration and revocation/replacement history. Default lifetime is seven days.

`POST /auth/refresh` rotates once and returns a new access token. Reusing an old refresh token revokes the entire family, including its replacement. Refresh requests for a user serialize through a database user lock. Frontend refresh calls should use a single-flight promise to avoid treating parallel refreshes as reuse.

`POST /auth/logout` revokes the cookie's family and removes the cookie. Password changes require the current password and revoke all refresh tokens for the account. Previously issued access JWTs remain valid until expiration unless the user is deactivated; there is no access-token blacklist.

## Browser protection

Development uses `COOKIE_SECURE=false`, `COOKIE_SAMESITE=lax` on localhost. Production configuration requires secure cookies, debug disabled and demo seeding disabled. Use HTTPS and explicit trusted CORS origins. Cookie-authenticated endpoints reject untrusted Origin headers and `Sec-Fetch-Site: cross-site`. Requests without Origin are allowed for nonbrowser clients; cross-site browser deployments need a deliberate cookie/CSRF design update.

Store access tokens in memory. Enable credentials for login, refresh and logout so the browser handles the HttpOnly cookie. Never put long-lived secrets in localStorage or frontend environment variables.

## Permission matrix

| Operation | Guest | Donor | Pending hospital | Verified hospital | Admin |
|---|---|---|---|---|---|
| General guidance/compatibility | yes | yes | yes | yes | yes |
| Own profile/history | no | yes | own hospital | own hospital | admin APIs |
| Compatible requests/respond | no | own donor | no | no | view/manage |
| Search donor records | no | no | no | yes | yes |
| Create requests | no | no | no | own hospital | verified hospital association |
| Confirm/cancel | no | no | existing own request | own request | any request |
| Platform statistics/manage users | no | no | no | no | yes |
| Notifications/chat history | no | own only | own only | own only | own only |

Identity changes to hospital name, registration or address reset verification to PENDING. Contact and location edits alone preserve verification. Accounts are deactivated, not deleted, preserving request/donation history. Administrators cannot disable the last active administrator.

Authentication and chat endpoints have an in-process limit of 20 attempts per source IP per minute. This suits the single-process contest environment. A multi-worker or public deployment needs a shared limiter and trusted proxy configuration.
