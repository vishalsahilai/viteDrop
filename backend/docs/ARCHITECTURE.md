# Architecture

```mermaid
flowchart TD
    Next[Future Next.js frontend] --> API[FastAPI endpoints]
    API --> Auth[Bearer authentication and ownership checks]
    Auth --> Services[Domain services]
    Services --> Repo[Shared retrieval and pagination]
    Services --> ORM[SQLAlchemy models]
    Repo --> ORM
    ORM --> DB[(PostgreSQL persistent volume)]
    API --> Chat[vitaDrop AI orchestration]
    Chat --> Local[Knowledge and fallback]
    Chat --> Provider[OpenAI or Gemini]
    Provider --> Registry[Validated read-only tool registry]
    Local --> Registry
    Registry --> Services
```

## Request lifecycle

FastAPI validates explicit input schemas, resolves a synchronous SQLAlchemy session and verifies JWT claims. The user is loaded from PostgreSQL on every authenticated request, so deactivation immediately blocks requests. Service authorization checks role and ownership separately. Services use shared lookup/pagination helpers and SQLAlchemy queries inside one request transaction. Pydantic response models and the safe serializer omit credential hashes. Successful requests commit; errors roll back.

## Domain boundaries

`auth_service` registers atomic user/profile pairs and manages opaque refresh families. Donor/hospital services manage profiles. `matching_service` filters actual database donors. `request_service` owns request access, transitions and responses. `donation_service` confirms actual units and recalculates progress. Admin/statistics services provide management and aggregate queries. Audit and notification helpers append records within the same transaction as their event.

Request status is derived from confirmed units and accepted responses. No arbitrary status endpoint exists. Active requests may be cancelled. A confirmed donation is immutable; accepted responses alone never increase received units.

## Concurrency

Responses and confirmations lock the request row, then the donor row. Concurrent responses to different requests serialize on the donor. Confirmation then checks existing units and unique response ownership before insertion. Unique `(donor_id, request_id)` and `donations.response_id` constraints provide additional protection. Admin status changes lock administrators in ID order to prevent disabling the last active administrator.

## Chatbot

The registry exposes twelve typed read-only tools. Server-side actor context is authoritative even if the model asks for unauthorized data. Tools reuse existing service functions. Tool records return directly in structured API results; external providers receive an allowlisted summary. Prompt text and bounded redacted conversation history are sent only when a provider is configured. Prompt redaction is basic, not a comprehensive data-loss prevention system; avoid entering sensitive patient data.

The application uses synchronous database sessions consistently, including HTTPX provider calls in synchronous endpoints. No worker queues, vector databases or outbound notification services are required.
