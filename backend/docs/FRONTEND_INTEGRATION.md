# Next.js integration

## URLs and transport

Browser API base: `http://localhost:8000/api/v1`. The future browser app is allowed at `http://localhost:3000`. Use identical hostname spelling for frontend and backend cookies. A future Next.js server container on the vitaDrop network can call `http://backend:8000/api/v1`; the browser cannot resolve the Docker service name. Public browser configuration must use the host-accessible API address. Keep all database credentials, JWT secrets and AI keys backend-only.

## Authentication example

```ts
import axios from 'axios';
const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1',
  withCredentials: true,
});
let accessToken: string | undefined;
api.interceptors.request.use(config => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`;
  return config;
});
async function login(email: string, password: string) {
  const response = await api.post('/auth/login', { email, password });
  accessToken = response.data.data.access_token;
  return response.data.data.user;
}
let refreshInFlight: Promise<void> | undefined;
function refresh(): Promise<void> {
  if (!refreshInFlight) refreshInFlight = api.post('/auth/refresh').then(r => {
    accessToken = r.data.data.access_token;
  }).finally(() => { refreshInFlight = undefined; });
  return refreshInFlight;
}
async function logout() {
  await api.post('/auth/logout');
  accessToken = undefined;
}
```

On a protected 401, refresh through a single in-flight request, then retry the original request once. Do not refresh recursively for login/refresh failures. On refresh failure clear in-memory identity and navigate to login. The refresh cookie is HttpOnly and must not be read from JavaScript. Do not persist long-lived authentication secrets in localStorage.

## Contracts

```ts
type BloodGroup = 'A+'|'A-'|'B+'|'B-'|'AB+'|'AB-'|'O+'|'O-';
type Role = 'DONOR'|'HOSPITAL'|'ADMIN';
type Status = 'OPEN'|'DONOR_FOUND'|'FULFILLED'|'CANCELLED';
type Urgency = 'CRITICAL'|'HIGH'|'NORMAL';
type Envelope<T> = { success: true; message: string; data: T };
type Page<T> = { items: T[]; total: number; page: number; page_size: number; total_pages: number };
type ApiError = { success: false; message: string; error: { code: string; details: Array<{location?: (string|number)[]; message?: string; type?: string}> } };
type Progress = { units_required: number; units_received: number; units_remaining: number; completion_percentage: number; accepted_donors: number; status: Status };
type ChatReply = { session_id: string|null; message_id: string|null; reply: string; mode: 'fallback'|'openai'|'gemini'; sources: string[]; structured_results: Array<{tool: string; data: unknown}>; suggested_actions: string[] };
```

UUIDs are strings. Timestamps are ISO 8601 with timezone; dates are `YYYY-MM-DD`, nullable for first-time donors. Page numbering starts at 1, default size 20, maximum 100. Use the generated [OpenAPI specification](openapi.json) to generate complete TypeScript contracts, including explicit donor/hospital/request/response/donation/notification/chat DTOs.

## Forms

| Form | Required fields | Optional fields |
|---|---|---|
| Donor registration | full_name, email, password, contact_number, blood_group, city, area | last_donation_date (null default), is_available (true default) |
| Hospital registration | full_name, email, password, hospital_name, contact_number, city, area, address | registration_number |
| Emergency request | blood_group, units_required (1–100), city, area, urgency, contact_number | notes; hospital_id required only for admin |
| Respond | response: ACCEPTED or DECLINED | none |
| Confirm | response_id | none; units are always one |
| Cancel | reason (1–500 characters) | none |
| Change password | current_password, new_password | none |

Use React Hook Form and Zod validation consistent with the generated schema, while always handling server errors. Unknown fields are rejected. Avoid sending read-only IDs, status or verification fields in profile patches. Empty names/locations, invalid phone formats, future donation dates and invalid enums produce 422. Patch fields may be omitted; null is supported only for last_donation_date, notes and registration_number.

## Page-to-endpoint map

| Future route | API operations |
|---|---|
| / | GET /matching/compatibility, POST /chat/public |
| /login | POST /auth/login, /auth/refresh, GET /auth/me |
| /register/donor | POST /auth/register/donor |
| /register/hospital | POST /auth/register/hospital |
| /donor/dashboard | GET /donors/me, /donors/me/compatible-requests, /notifications/unread-count |
| /donor/profile | GET/PATCH /donors/me, PATCH /donors/me/availability |
| /donor/requests | GET /donors/me/compatible-requests; POST /requests/{id}/respond |
| /donor/responses | GET /donors/me/responses |
| /donor/history | GET /donors/me/donations |
| /hospital/dashboard | GET /hospitals/me, /hospitals/me/requests; GET /requests/{id}/progress |
| /hospital/profile | GET/PATCH /hospitals/me |
| /hospital/requests | GET /hospitals/me/requests |
| /hospital/requests/new | POST /requests |
| /hospital/requests/[id] | GET/PATCH /requests/{id}; GET /matches, /responses, /progress; POST /cancel, /confirm-donation under that request |
| /hospital/search | GET /matching/donors |
| /admin/dashboard | GET /admin/stats |
| /admin/donors | GET /admin/donors, GET/PATCH /admin/donors/{id} |
| /admin/hospitals | GET /admin/hospitals; PATCH /admin/hospitals/{id}/verification |
| /admin/requests | GET /admin/requests; authorized request management endpoints |
| /admin/users | GET /admin/users; PATCH /admin/users/{id}/status |
| /admin/analytics | GET /admin/stats, /admin/donations, /admin/audit-logs |
| /assistant | POST/GET /chat/sessions; GET/DELETE /chat/sessions/{id}; POST /chat/sessions/{id}/messages |
| /notifications | GET /notifications, /notifications/unread-count; PATCH /notifications/read-all, /notifications/{id}/read; DELETE /notifications/{id} |

## Example requests

```ts
const matches = await api.get('/matching/donors', {
  params: { blood_group: 'A+', city: 'Karachi', preferred_area: 'Gulshan', page: 1 }
}); // Axios encodes '+' correctly.
const request = await api.post('/requests', {
  blood_group: 'A+', units_required: 2, city: 'Karachi', area: 'Gulshan',
  urgency: 'CRITICAL', contact_number: '+923001234567'
});
const accepted = await api.post(`/requests/${request.data.data.id}/respond`, { response: 'ACCEPTED' });
// This last call belongs to a DONOR session, while creation belongs to a verified HOSPITAL session.
```

Progress example shape: `{units_required: 2, units_received: 1, units_remaining: 1, completion_percentage: 50, accepted_donors: 1, status: 'DONOR_FOUND'}`. Values are calculated from actual confirmed donations. Do not display accepted donors as received units.

Admin statistics contain `donors`, `hospitals`, `requests`, `donations`, `availability_by_blood_group`, `requests_by_status`, `requests_by_urgency`, `recent_requests`, and `recent_donors`. Zero-count groups are included. Donor/hospital dashboards compose their own permitted profile, list, progress and notification APIs; there is no fabricated dashboard response.

Chatbot responses contain explanatory text plus authorized structured records. Render structured results through typed tool-specific components and treat text as untrusted content. The chatbot performs no writes. Persisted conversation metadata does not duplicate private tool results; fetch authorized live data when needed.

## Errors and cache updates

Handle 401 by session recovery, 403 by showing verification/permission guidance, 404 as missing, 409 as a state conflict requiring refetch, 422 as field errors, and 429 as a temporary limit. Validation locations start with body/query/path, then the field. Successful requests use an envelope; 204 deletion has no body.

TanStack Query keys should include actor identity and filters. Invalidate request detail/progress/responses, donor availability/history, notifications and relevant dashboard queries after mutations. Clear all account-specific query caches on logout. Notifications can be polled periodically; there is no WebSocket/SMS/email delivery in this phase.
