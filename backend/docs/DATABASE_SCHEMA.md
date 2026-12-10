# Database schema

Generated from SQLAlchemy metadata. PostgreSQL UUID primary keys, timezone-aware timestamps and application-side UUID/timestamp defaults are used throughout. All persistent application state is in these eleven tables; Alembic additionally maintains alembic_version.

Historical records use restrictive foreign keys rather than destructive cascades. Only explicit deletion of a chat session removes its own messages through ORM cascade.

## users

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| full_name | VARCHAR(120) | no | — |
| email | VARCHAR(254) | no | unique |
| password_hash | VARCHAR(255) | no | — |
| role | VARCHAR(8) | no | — |
| is_active | BOOLEAN | no | — |
| id | CHAR(32) | no | primary key |
| updated_at | DATETIME | no | — |
| created_at | DATETIME | no | — |

Check `ck_users_role`: `users.role IN (__[POSTCOMPILE_param_1])`.

Indexes: `ix_users_created_at` (created_at); `ix_users_email` (email) UNIQUE; `ix_users_role` (role).

## audit_logs

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| actor_id | CHAR(32) | yes | FK → users.id |
| action | VARCHAR(100) | no | — |
| entity_type | VARCHAR(100) | no | — |
| entity_id | CHAR(32) | yes | — |
| details | JSONB | no | — |
| id | CHAR(32) | no | primary key |
| created_at | DATETIME | no | — |

Indexes: `ix_audit_logs_action` (action); `ix_audit_logs_actor_id` (actor_id); `ix_audit_logs_created_at` (created_at); `ix_audit_logs_entity_type` (entity_type).

## chat_sessions

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| user_id | CHAR(32) | no | FK → users.id |
| title | VARCHAR(100) | no | — |
| id | CHAR(32) | no | primary key |
| updated_at | DATETIME | no | — |
| created_at | DATETIME | no | — |

Indexes: `ix_chat_sessions_created_at` (created_at); `ix_chat_sessions_user_id` (user_id).

## donors

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| user_id | CHAR(32) | no | unique, FK → users.id |
| blood_group | VARCHAR(3) | no | — |
| contact_number | VARCHAR(20) | no | — |
| city | VARCHAR(100) | no | — |
| area | VARCHAR(100) | no | — |
| last_donation_date | DATE | yes | — |
| is_available | BOOLEAN | no | — |
| id | CHAR(32) | no | primary key |
| updated_at | DATETIME | no | — |
| created_at | DATETIME | no | — |

Unique: `user_id`.

Check `ck_donors_bloodgroup`: `donors.blood_group IN (__[POSTCOMPILE_param_1])`.

Indexes: `ix_donors_area` (area); `ix_donors_blood_group` (blood_group); `ix_donors_city` (city); `ix_donors_created_at` (created_at); `ix_donors_is_available` (is_available); `ix_donors_matching` (blood_group, is_available, city).

## hospitals

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| user_id | CHAR(32) | no | unique, FK → users.id |
| hospital_name | VARCHAR(160) | no | — |
| registration_number | VARCHAR(100) | yes | — |
| contact_number | VARCHAR(20) | no | — |
| city | VARCHAR(100) | no | — |
| area | VARCHAR(100) | no | — |
| address | VARCHAR(500) | no | — |
| verification_status | VARCHAR(8) | no | — |
| verified_at | DATETIME | yes | — |
| verified_by | CHAR(32) | yes | FK → users.id |
| id | CHAR(32) | no | primary key |
| updated_at | DATETIME | no | — |
| created_at | DATETIME | no | — |

Unique: `user_id`.

Check `ck_hospitals_verificationstatus`: `hospitals.verification_status IN (__[POSTCOMPILE_param_1])`.

Indexes: `ix_hospitals_city` (city); `ix_hospitals_created_at` (created_at).

## notifications

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| user_id | CHAR(32) | no | FK → users.id |
| title | VARCHAR(160) | no | — |
| message | VARCHAR(1000) | no | — |
| type | VARCHAR(22) | no | — |
| reference_id | CHAR(32) | yes | — |
| is_read | BOOLEAN | no | — |
| read_at | DATETIME | yes | — |
| id | CHAR(32) | no | primary key |
| created_at | DATETIME | no | — |

Check `ck_notifications_notificationtype`: `notifications.type IN (__[POSTCOMPILE_param_1])`.

Indexes: `ix_notifications_created_at` (created_at); `ix_notifications_unread` (user_id, is_read); `ix_notifications_user_id` (user_id).

## refresh_tokens

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| user_id | CHAR(32) | no | FK → users.id |
| token_hash | VARCHAR(64) | no | unique |
| token_family_id | CHAR(32) | no | — |
| expires_at | DATETIME | no | — |
| revoked_at | DATETIME | yes | — |
| replaced_by | CHAR(32) | yes | FK → refresh_tokens.id |
| id | CHAR(32) | no | primary key |
| created_at | DATETIME | no | — |

Indexes: `ix_refresh_tokens_created_at` (created_at); `ix_refresh_tokens_token_family_id` (token_family_id); `ix_refresh_tokens_token_hash` (token_hash) UNIQUE; `ix_refresh_tokens_user_id` (user_id).

## blood_requests

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| created_by | CHAR(32) | no | FK → users.id |
| hospital_id | CHAR(32) | no | FK → hospitals.id |
| hospital_name | VARCHAR(160) | no | — |
| blood_group | VARCHAR(3) | no | — |
| units_required | INTEGER | no | — |
| city | VARCHAR(100) | no | — |
| area | VARCHAR(100) | no | — |
| urgency | VARCHAR(8) | no | — |
| contact_number | VARCHAR(20) | no | — |
| notes | VARCHAR(2000) | yes | — |
| status | VARCHAR(11) | no | — |
| fulfilled_at | DATETIME | yes | — |
| cancelled_at | DATETIME | yes | — |
| cancellation_reason | VARCHAR(500) | yes | — |
| id | CHAR(32) | no | primary key |
| updated_at | DATETIME | no | — |
| created_at | DATETIME | no | — |

Check `ck_blood_requests_bloodgroup`: `blood_requests.blood_group IN (__[POSTCOMPILE_param_1])`.

Check `ck_blood_requests_urgency`: `blood_requests.urgency IN (__[POSTCOMPILE_param_1])`.

Check `ck_blood_requests_positive_units`: `units_required > 0`.

Check `ck_blood_requests_requeststatus`: `blood_requests.status IN (__[POSTCOMPILE_param_1])`.

Indexes: `ix_blood_requests_blood_group` (blood_group); `ix_blood_requests_city` (city); `ix_blood_requests_created_at` (created_at); `ix_blood_requests_hospital_id` (hospital_id); `ix_blood_requests_status` (status); `ix_blood_requests_urgency` (urgency).

## chat_messages

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| session_id | CHAR(32) | no | FK → chat_sessions.id |
| role | VARCHAR(20) | no | — |
| content | TEXT | no | — |
| message_metadata | JSONB | no | — |
| id | CHAR(32) | no | primary key |
| created_at | DATETIME | no | — |

Indexes: `ix_chat_messages_created_at` (created_at); `ix_chat_messages_session_id` (session_id).

## donor_responses

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| donor_id | CHAR(32) | no | FK → donors.id |
| request_id | CHAR(32) | no | FK → blood_requests.id |
| response | VARCHAR(8) | no | — |
| responded_at | DATETIME | no | — |
| updated_at | DATETIME | no | — |
| id | CHAR(32) | no | primary key |

Check `ck_donor_responses_responsestatus`: `donor_responses.response IN (__[POSTCOMPILE_param_1])`.

Unique: `donor_id, request_id`.

Indexes: `ix_donor_responses_donor_id` (donor_id); `ix_donor_responses_request_id` (request_id).

## donations

| Field | Type | Nullable | Constraints / references |
|---|---|---|---|
| response_id | CHAR(32) | no | unique, FK → donor_responses.id |
| units | INTEGER | no | — |
| confirmed_by | CHAR(32) | no | FK → users.id |
| confirmed_at | DATETIME | no | — |
| id | CHAR(32) | no | primary key |

Unique: `response_id`.

Check `ck_donations_one_unit`: `units = 1`.

Indexes: primary/unique constraints only.

## Relationships

```mermaid
erDiagram
    users ||--o| donors : profile
    users ||--o| hospitals : profile
    hospitals ||--o{ blood_requests : owns
    donors ||--o{ donor_responses : responds
    blood_requests ||--o{ donor_responses : receives
    donor_responses ||--o| donations : confirmed
    users ||--o{ notifications : receives
    users ||--o{ chat_sessions : owns
    chat_sessions ||--o{ chat_messages : contains
    users ||--o{ audit_logs : acts
    users ||--o{ refresh_tokens : authenticates
```

Donor/user and hospital/user relationships are unique one-to-one. Refresh tokens store SHA-256 token hashes only. Chat message metadata and audit details use PostgreSQL JSONB. Request status and enum values have database check constraints. Donation response IDs are unique and units are constrained to one.

Email normalization, future donation date checks, role/ownership rules, request lifecycle and active commitment conflicts are enforced in application services; row locks serialize concurrent changes. Migrations contain explicit DDL and are independent of later model edits.
