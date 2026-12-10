"""Export the real API schema and database metadata for frontend developers."""

import json
from pathlib import Path

from sqlalchemy import CheckConstraint, UniqueConstraint

from app.main import app
from app.models import Base

DOCS = Path(__file__).resolve().parents[1] / "docs"


def permissions(path):
    if "/admin/" in path:
        return "ADMIN"
    if (
        path.startswith("/health")
        or path.endswith(("/compatibility", "/chat/public"))
        or "/compatible-groups/" in path
        or "/register/" in path
        or path.endswith(("/login", "/refresh", "/logout"))
    ):
        return "Public; cookie/origin checks for authentication flows"
    if "/matching/donors" in path or "/donors/search" in path:
        return "Verified HOSPITAL or ADMIN"
    if "/donors/me" in path:
        return "DONOR, own records"
    if "/hospitals/me" in path:
        return "HOSPITAL, own records"
    if "/requests" in path:
        return "Role and request ownership/compatibility checks; see operation notes"
    if "/notifications" in path or "/chat/sessions" in path:
        return "Authenticated, own records only"
    return "Authenticated; role and resource ownership checked"


def export():
    spec = app.openapi()
    (DOCS / "openapi.json").write_text(json.dumps(spec, indent=2) + "\n")
    api = [
        "# API reference",
        "",
        "Generated from the running application definitions. Prefix `/api/v1` except `/health*`. Swagger `/docs`, ReDoc `/redoc`, machine contract [openapi.json](openapi.json).",
        "",
        "All success bodies use `{success,message,data}`. Lists wrap `{items,total,page,page_size,total_pages}`. Delete endpoints return 204 without a body. Inputs and complete response definitions appear in the generated specification.",
        "",
        "## Operations",
        "",
        "| Method | Path | Permission | Body schema | Success | Query parameters |",
        "|---|---|---|---|---|---|",
    ]
    count = 0
    for path, methods in spec["paths"].items():
        for method, operation in methods.items():
            if method not in ("get", "post", "patch", "delete"):
                continue
            count += 1
            schema = (
                operation.get("requestBody", {})
                .get("content", {})
                .get("application/json", {})
                .get("schema", {})
            )
            body = schema.get("$ref", "").split("/")[-1] or "—"
            success = ", ".join(code for code in operation["responses"] if code.startswith("2"))
            params = (
                ", ".join(
                    p["name"] + (" (required)" if p.get("required") else "")
                    for p in operation.get("parameters", [])
                    if p["in"] == "query"
                )
                or "—"
            )
            api.append(
                f"| {method.upper()} | `{path}` | {permissions(path)} | {body} | {success} | {params} |"
            )
    api.extend(
        [
            "",
            f"Total operations: **{count}**.",
            "",
            "## Business permissions and transitions",
            "",
            "- Request creation: verified hospital for its own profile, or ADMIN with a verified active hospital_id. Hospital name is a server-side snapshot.",
            "- Request listing: hospitals see their own; donors see compatible groups; administrators see all. Detail/progress requires compatibility or an existing donor response, or hospital ownership/admin.",
            "- Respond: DONOR only, compatible group and active request. Acceptance requires availability and no conflicting active commitment. Duplicate identical responses return 409; changes are allowed before confirmation.",
            "- Confirm/cancel/edit/response listing/matches: request-owning hospital or ADMIN. Matching additionally requires verified search permission. Confirmation is one unit per accepted response, with duplicates and overfills rejected.",
            "- Patches cannot change committed request blood group/location or lower units below confirmed units. Status is derived, never accepted from arbitrary JSON.",
            "- Donor detail: own donor, verified hospital or ADMIN. Donor contact information is protected from guests and other donors.",
            "- Password change: current password required; revokes all refresh sessions. Refresh/logout require appropriate cookie origin protections.",
            "",
            "## Response examples",
            "",
            "A request progress result has this shape (example numbers are illustrative):",
            "",
            "```json",
            json.dumps(
                {
                    "success": True,
                    "message": "Operation completed successfully",
                    "data": {
                        "units_required": 2,
                        "units_received": 1,
                        "units_remaining": 1,
                        "completion_percentage": 50,
                        "accepted_donors": 1,
                        "status": "DONOR_FOUND",
                    },
                },
                indent=2,
            ),
            "```",
            "",
            "A validation error omits raw input values:",
            "",
            "```json",
            json.dumps(
                {
                    "success": False,
                    "message": "Validation failed",
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "details": [
                            {
                                "location": ["body", "units_required"],
                                "message": "Input should be greater than or equal to 1",
                                "type": "greater_than_equal",
                            }
                        ],
                    },
                },
                indent=2,
            ),
            "```",
            "",
            "## Errors and pagination",
            "",
            "400 invalid operation; 401 missing/expired/invalid authentication; 403 insufficient permission or untrusted origin; 404 missing record; 409 conflicting or closed state; 422 invalid input; 429 source-IP limit; 500 unexpected error; 503 unavailable readiness/chatbot.",
            "",
            "`page >= 1`; `1 <= page_size <= 100`, default 20. UUID path fields and enums are validated. Query strings are URL encoded, especially `+` blood groups. ISO timestamps include timezone, date fields use YYYY-MM-DD.",
            "",
            "Request filters: blood_group, city, area, urgency, status, hospital_id, created_from, created_to; sorting is CRITICAL, HIGH, NORMAL then newest timestamp and UUID. Search filters: recipient blood_group, city, strict area, exact_match_only, is_available, name, preferred_area, page/page_size. Admin lists expose role/status/location/audit filters shown above.",
            "",
            "See [frontend integration](FRONTEND_INTEGRATION.md) for full forms, token handling and examples, [authentication](AUTHENTICATION.md) for RBAC, and [chatbot](CHATBOT.md) for tool contracts.",
        ]
    )
    (DOCS / "API_REFERENCE.md").write_text("\n".join(api) + "\n")
    schema_doc = [
        "# Database schema",
        "",
        "Generated from SQLAlchemy metadata. PostgreSQL UUID primary keys, timezone-aware timestamps and application-side UUID/timestamp defaults are used throughout. All persistent application state is in these eleven tables; Alembic additionally maintains alembic_version.",
        "",
        "Historical records use restrictive foreign keys rather than destructive cascades. Only explicit deletion of a chat session removes its own messages through ORM cascade.",
        "",
    ]
    for table in Base.metadata.sorted_tables:
        schema_doc.extend(
            [
                f"## {table.name}",
                "",
                "| Field | Type | Nullable | Constraints / references |",
                "|---|---|---|---|",
            ]
        )
        for column in table.columns:
            flags = ["primary key"] if column.primary_key else []
            if column.unique:
                flags.append("unique")
            flags.extend("FK → " + fk.target_fullname for fk in column.foreign_keys)
            schema_doc.append(
                f'| {column.name} | {column.type} | {"yes" if column.nullable else "no"} | {", ".join(flags) or "—"} |'
            )
        for constraint in table.constraints:
            if isinstance(constraint, CheckConstraint):
                schema_doc.extend(["", f"Check `{constraint.name}`: `{constraint.sqltext}`."])
            if isinstance(constraint, UniqueConstraint):
                schema_doc.extend(["", "Unique: `" + ", ".join(c.name for c in constraint.columns) + "`."])
        schema_doc.extend(
            [
                "",
                "Indexes: "
                + (
                    "; ".join(
                        f'`{i.name}` ({", ".join(c.name for c in i.columns)})'
                        + (" UNIQUE" if i.unique else "")
                        for i in sorted(table.indexes, key=lambda i: i.name)
                    )
                    or "primary/unique constraints only"
                )
                + ".",
                "",
            ]
        )
    schema_doc.extend(
        [
            "## Relationships",
            "",
            "```mermaid",
            "erDiagram",
            "    users ||--o| donors : profile",
            "    users ||--o| hospitals : profile",
            "    hospitals ||--o{ blood_requests : owns",
            "    donors ||--o{ donor_responses : responds",
            "    blood_requests ||--o{ donor_responses : receives",
            "    donor_responses ||--o| donations : confirmed",
            "    users ||--o{ notifications : receives",
            "    users ||--o{ chat_sessions : owns",
            "    chat_sessions ||--o{ chat_messages : contains",
            "    users ||--o{ audit_logs : acts",
            "    users ||--o{ refresh_tokens : authenticates",
            "```",
            "",
            "Donor/user and hospital/user relationships are unique one-to-one. Refresh tokens store SHA-256 token hashes only. Chat message metadata and audit details use PostgreSQL JSONB. Request status and enum values have database check constraints. Donation response IDs are unique and units are constrained to one.",
            "",
            "Email normalization, future donation date checks, role/ownership rules, request lifecycle and active commitment conflicts are enforced in application services; row locks serialize concurrent changes. Migrations contain explicit DDL and are independent of later model edits.",
        ]
    )
    (DOCS / "DATABASE_SCHEMA.md").write_text("\n".join(schema_doc) + "\n")
    print(f"Exported {count} API operations and {len(Base.metadata.tables)} application tables.")


if __name__ == "__main__":
    export()
