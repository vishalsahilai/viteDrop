# API reference

Generated from the running application definitions. Prefix `/api/v1` except `/health*`. Swagger `/docs`, ReDoc `/redoc`, machine contract [openapi.json](openapi.json).

All success bodies use `{success,message,data}`. Lists wrap `{items,total,page,page_size,total_pages}`. Delete endpoints return 204 without a body. Inputs and complete response definitions appear in the generated specification.

## Operations

| Method | Path | Permission | Body schema | Success | Query parameters |
|---|---|---|---|---|---|
| POST | `/api/v1/auth/register/donor` | Public; cookie/origin checks for authentication flows | DonorRegistration | 201 | — |
| POST | `/api/v1/auth/register/hospital` | Public; cookie/origin checks for authentication flows | HospitalRegistration | 201 | — |
| POST | `/api/v1/auth/login` | Public; cookie/origin checks for authentication flows | Login | 200 | — |
| POST | `/api/v1/auth/refresh` | Public; cookie/origin checks for authentication flows | — | 200 | — |
| POST | `/api/v1/auth/logout` | Public; cookie/origin checks for authentication flows | — | 200 | — |
| GET | `/api/v1/auth/me` | Authenticated; role and resource ownership checked | — | 200 | — |
| POST | `/api/v1/auth/change-password` | Authenticated; role and resource ownership checked | PasswordChange | 200 | — |
| GET | `/api/v1/users/me` | Authenticated; role and resource ownership checked | — | 200 | — |
| PATCH | `/api/v1/users/me` | Authenticated; role and resource ownership checked | UserPatch | 200 | — |
| GET | `/api/v1/donors/me` | DONOR, own records | — | 200 | — |
| PATCH | `/api/v1/donors/me` | DONOR, own records | DonorPatch | 200 | — |
| PATCH | `/api/v1/donors/me/availability` | DONOR, own records | Availability | 200 | — |
| GET | `/api/v1/donors/me/responses` | DONOR, own records | — | 200 | page, page_size |
| GET | `/api/v1/donors/me/donations` | DONOR, own records | — | 200 | page, page_size |
| GET | `/api/v1/donors/me/compatible-requests` | DONOR, own records | — | 200 | page, page_size |
| GET | `/api/v1/donors/search` | Verified HOSPITAL or ADMIN | — | 200 | blood_group (required), city, area, exact_match_only, is_available, name, preferred_area, page, page_size |
| GET | `/api/v1/donors/{donor_id}` | Authenticated; role and resource ownership checked | — | 200 | — |
| GET | `/api/v1/hospitals/me` | HOSPITAL, own records | — | 200 | — |
| PATCH | `/api/v1/hospitals/me` | HOSPITAL, own records | HospitalPatch | 200 | — |
| GET | `/api/v1/hospitals/me/requests` | HOSPITAL, own records | — | 200 | page, page_size |
| POST | `/api/v1/requests` | Role and request ownership/compatibility checks; see operation notes | RequestCreate | 201 | — |
| GET | `/api/v1/requests` | Role and request ownership/compatibility checks; see operation notes | — | 200 | page, page_size, blood_group, city, area, urgency, status, hospital_id, created_from, created_to |
| GET | `/api/v1/requests/{request_id}` | Role and request ownership/compatibility checks; see operation notes | — | 200 | — |
| PATCH | `/api/v1/requests/{request_id}` | Role and request ownership/compatibility checks; see operation notes | RequestPatch | 200 | — |
| GET | `/api/v1/requests/{request_id}/matches` | Role and request ownership/compatibility checks; see operation notes | — | 200 | page, page_size |
| GET | `/api/v1/requests/{request_id}/responses` | Role and request ownership/compatibility checks; see operation notes | — | 200 | page, page_size |
| GET | `/api/v1/requests/{request_id}/progress` | Role and request ownership/compatibility checks; see operation notes | — | 200 | — |
| POST | `/api/v1/requests/{request_id}/respond` | Role and request ownership/compatibility checks; see operation notes | Respond | 200 | — |
| POST | `/api/v1/requests/{request_id}/cancel` | Role and request ownership/compatibility checks; see operation notes | Cancel | 200 | — |
| POST | `/api/v1/requests/{request_id}/confirm-donation` | Role and request ownership/compatibility checks; see operation notes | Confirm | 200 | — |
| GET | `/api/v1/matching/donors` | Verified HOSPITAL or ADMIN | — | 200 | blood_group (required), city, area, exact_match_only, is_available, name, preferred_area, page, page_size |
| GET | `/api/v1/matching/compatibility` | Public; cookie/origin checks for authentication flows | — | 200 | donor_group, recipient_group |
| GET | `/api/v1/matching/compatible-groups/{blood_group}` | Public; cookie/origin checks for authentication flows | — | 200 | — |
| GET | `/api/v1/donations/me` | Authenticated; role and resource ownership checked | — | 200 | page, page_size |
| GET | `/api/v1/donations/{donation_id}` | Authenticated; role and resource ownership checked | — | 200 | — |
| GET | `/api/v1/notifications` | Authenticated, own records only | — | 200 | page, page_size |
| GET | `/api/v1/notifications/unread-count` | Authenticated, own records only | — | 200 | — |
| PATCH | `/api/v1/notifications/read-all` | Authenticated, own records only | — | 200 | — |
| PATCH | `/api/v1/notifications/{notification_id}/read` | Authenticated, own records only | — | 200 | — |
| DELETE | `/api/v1/notifications/{notification_id}` | Authenticated, own records only | — | 204 | — |
| POST | `/api/v1/chat/public` | Public; cookie/origin checks for authentication flows | ChatInput | 200 | — |
| POST | `/api/v1/chat/sessions` | Authenticated, own records only | SessionCreate | 201 | — |
| GET | `/api/v1/chat/sessions` | Authenticated, own records only | — | 200 | page, page_size |
| GET | `/api/v1/chat/sessions/{session_id}` | Authenticated, own records only | — | 200 | page, page_size |
| DELETE | `/api/v1/chat/sessions/{session_id}` | Authenticated, own records only | — | 204 | — |
| POST | `/api/v1/chat/sessions/{session_id}/messages` | Authenticated, own records only | ChatInput | 200 | — |
| GET | `/api/v1/admin/stats` | ADMIN | — | 200 | — |
| GET | `/api/v1/admin/users` | ADMIN | — | 200 | role, is_active, search, page, page_size |
| PATCH | `/api/v1/admin/users/{user_id}/status` | ADMIN | UserStatus | 200 | — |
| GET | `/api/v1/admin/donors` | ADMIN | — | 200 | blood_group, city, area, is_available, page, page_size |
| GET | `/api/v1/admin/donors/{donor_id}` | ADMIN | — | 200 | — |
| PATCH | `/api/v1/admin/donors/{donor_id}` | ADMIN | DonorPatch | 200 | — |
| GET | `/api/v1/admin/hospitals` | ADMIN | — | 200 | verification_status, page, page_size |
| PATCH | `/api/v1/admin/hospitals/{hospital_id}/verification` | ADMIN | Verification | 200 | — |
| GET | `/api/v1/admin/requests` | ADMIN | — | 200 | page, page_size, blood_group, city, area, urgency, status, hospital_id, created_from, created_to |
| GET | `/api/v1/admin/requests/{request_id}` | ADMIN | — | 200 | — |
| POST | `/api/v1/admin/requests/{request_id}/cancel` | ADMIN | Cancel | 200 | — |
| GET | `/api/v1/admin/donations` | ADMIN | — | 200 | page, page_size |
| GET | `/api/v1/admin/audit-logs` | ADMIN | — | 200 | action, actor_id, entity_type, created_from, created_to, page, page_size |
| GET | `/health/live` | Public; cookie/origin checks for authentication flows | — | 200 | — |
| GET | `/health` | Public; cookie/origin checks for authentication flows | — | 200 | — |
| GET | `/health/ready` | Public; cookie/origin checks for authentication flows | — | 200 | — |

Total operations: **62**.

## Business permissions and transitions

- Request creation: verified hospital for its own profile, or ADMIN with a verified active hospital_id. Hospital name is a server-side snapshot.
- Request listing: hospitals see their own; donors see compatible groups; administrators see all. Detail/progress requires compatibility or an existing donor response, or hospital ownership/admin.
- Respond: DONOR only, compatible group and active request. Acceptance requires availability and no conflicting active commitment. Duplicate identical responses return 409; changes are allowed before confirmation.
- Confirm/cancel/edit/response listing/matches: request-owning hospital or ADMIN. Matching additionally requires verified search permission. Confirmation is one unit per accepted response, with duplicates and overfills rejected.
- Patches cannot change committed request blood group/location or lower units below confirmed units. Status is derived, never accepted from arbitrary JSON.
- Donor detail: own donor, verified hospital or ADMIN. Donor contact information is protected from guests and other donors.
- Password change: current password required; revokes all refresh sessions. Refresh/logout require appropriate cookie origin protections.

## Response examples

A request progress result has this shape (example numbers are illustrative):

```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {
    "units_required": 2,
    "units_received": 1,
    "units_remaining": 1,
    "completion_percentage": 50,
    "accepted_donors": 1,
    "status": "DONOR_FOUND"
  }
}
```

A validation error omits raw input values:

```json
{
  "success": false,
  "message": "Validation failed",
  "error": {
    "code": "VALIDATION_ERROR",
    "details": [
      {
        "location": [
          "body",
          "units_required"
        ],
        "message": "Input should be greater than or equal to 1",
        "type": "greater_than_equal"
      }
    ]
  }
}
```

## Errors and pagination

400 invalid operation; 401 missing/expired/invalid authentication; 403 insufficient permission or untrusted origin; 404 missing record; 409 conflicting or closed state; 422 invalid input; 429 source-IP limit; 500 unexpected error; 503 unavailable readiness/chatbot.

`page >= 1`; `1 <= page_size <= 100`, default 20. UUID path fields and enums are validated. Query strings are URL encoded, especially `+` blood groups. ISO timestamps include timezone, date fields use YYYY-MM-DD.

Request filters: blood_group, city, area, urgency, status, hospital_id, created_from, created_to; sorting is CRITICAL, HIGH, NORMAL then newest timestamp and UUID. Search filters: recipient blood_group, city, strict area, exact_match_only, is_available, name, preferred_area, page/page_size. Admin lists expose role/status/location/audit filters shown above.

See [frontend integration](FRONTEND_INTEGRATION.md) for full forms, token handling and examples, [authentication](AUTHENTICATION.md) for RBAC, and [chatbot](CHATBOT.md) for tool contracts.
