# GODASE AI — Shared API Contracts

Type-safe contracts shared between:
- `apps/api` (FastAPI + Pydantic v2 schemas under `apps/api/app/schemas/`)
- `apps/widget` (`@godase-ai/shared-types`)
- `apps/admin` (`@godase-ai/shared-types`)

The authoritative runtime OpenAPI 3.1 schema is served dynamically at `/api/v1/openapi.json` and documented in `docs/API.md`.
