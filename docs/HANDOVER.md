# GODASE AI — Handover Documentation & Known Limitations

**Project:** GODASE AI — Intelligent Business Assistant for Godase Consultancy Services  
**Prototype Update Date:** 2026-12-24 (Audit & Hardening Polish on `improve/repository-quality`)  
**Status:** Independently built prototype ready for technical evaluation by GCS leadership.

---

## 1. Handover Inventory
- **Backend API & RAG Engine:** `apps/api/` (FastAPI, SQLAlchemy 2, Alembic `0001_initial_schema` + `0002_index_parity`, pgvector/tsvector hybrid retrieval)
- **Customer Chat Widget:** `apps/widget/` (`dist/widget.js` Shadow DOM Web Component, 305.11 kB / gzip 91.24 kB)
- **Admin Dashboard:** `apps/admin/` (Next.js App Router + Tailwind + RBAC + `/admin/audit-logs`)
- **Demo Integration Site:** `apps/demo/` (Independent demo HTML embedding `widget.js`)
- **Verified GCS Knowledge Base:** `knowledge_base/` (Company, Services, Industries, Sangola/Maharashtra Locations, FAQs, Policies)
- **Infrastructure & CI/CD:** `docker-compose.yml`, `infrastructure/docker/`, `infrastructure/nginx/nginx.conf`, `.env.example`, `.github/workflows/ci.yml`, `CONTRIBUTING.md`
- **Documentation & Screenshots:** `docs/PROJECT_AUDIT.md`, `GCS_REQUIREMENTS_COMPLIANCE.md`, `GCS_BUSINESS_RESEARCH.md`, `SRS.md`, `ARCHITECTURE.md`, `DATABASE.md`, `API.md`, `SECURITY.md`, `SECURITY_REVIEW.md`, `TESTING_REPORT.md`, `EVALUATION.md`, `DEPLOYMENT.md`, `INTEGRATION.md`, `HANDOVER.md`, `IMPROVEMENT_SUMMARY.md`, `docs/screenshots/`

---

## 2. Dependency & License Summary
| Component | Key Dependencies | License Category |
| :--- | :--- | :--- |
| Backend (`apps/api`) | FastAPI (MIT), SQLAlchemy (MIT), Pydantic (MIT), psycopg (LGPL-3.0), pgvector (PostgreSQL), Alembic (MIT), PyJWT (MIT), argon2-cffi (MIT), pypdf (BSD-3), python-docx (MIT), rank-bm25 (Apache-2.0), numpy (BSD-3), httpx (BSD-3), redis (MIT) | Permissive OSS / LGPL |
| Widget (`apps/widget`) | React 19 (MIT), Vite 6 (MIT), Tailwind CSS 4 (MIT), Lucide Icons (ISC) | Permissive OSS |
| Admin (`apps/admin`) | Next.js 15 (MIT), React 19 (MIT), Tailwind CSS 4 (MIT), Lucide Icons (ISC) | Permissive OSS |
| Infrastructure | PostgreSQL 16 + pgvector (PostgreSQL License), Redis 7 (BSD-3/RSALv2/SSPLv1), Nginx (2-clause BSD) | Standard Container Images |

---

## 3. Environment & Runtime Constraints Observed During Verification
1. **Offline Automated Suites Default to `local_grounded`:** Automated unit, integration, security, Playwright E2E, and 345-case AI evaluation runs explicitly set `AI_PROVIDER=local_grounded` for deterministic CI repeatability. `OPENAI_API_KEY` was not configured or tested live; Gemini API integration was earlier verified against live Google Gemini API endpoints with a user-provided key (`GEMINI_API_KEY`, kept strictly in gitignored `.env`).
2. **Docker Desktop Daemon Unavailable in Local Windows Execution Host:** `docker-compose.yml`, `api.Dockerfile`, `widget.Dockerfile`, `admin.Dockerfile`, `init-db.sql`, `.dockerignore`, and `nginx.conf` are configured for multi-container PostgreSQL 16 + pgvector + Redis + Nginx, and `alembic upgrade head` (`0001_initial_schema` → `0002_index_parity`) passed on SQLite, while live multi-container `docker compose up` against `pgvector/pgvector:pg16` + Redis remains unexecuted here because Docker Desktop's engine pipe was not running. **Action on handover:** Execute `docker compose up --build -d`, run `alembic upgrade head`, and run backend integration tests against PostgreSQL + pgvector on a Docker host.
3. **Outbound Handoff Webhook / Email Not Wired:** `HANDOFF_WEBHOOK_URL` defaults to empty; `HandoffRequest` records honestly report `notification_dispatched: false` until GCS configures its real webhook/SMTP relay.
4. **Items Requiring GCS Business Confirmation:** Exact package pricing, binding project timelines, GoOnlineUp™ GA date, registered street address (`falconebiz.com` Medshingi entry vs `godaseconsultancy.com` Pune/Mumbai listing), and official production approval.

---

## 4. Production Adoption Checklist for GCS Technical Team
1. Review and confirm all facts in `docs/GCS_BUSINESS_RESEARCH.md` and `knowledge_base/policies/unverified_and_confirmation_required.md`.
2. Provision production `.env` with strong secrets (`SECRET_KEY`, `POSTGRES_PASSWORD`), `GEMINI_API_KEY` / `OPENAI_API_KEY`, and exact `CORS_ALLOWED_ORIGINS`.
3. Rotate `BOOTSTRAP_ADMIN_EMAIL` / `BOOTSTRAP_ADMIN_PASSWORD` immediately upon first Admin login and create per-staff RBAC accounts.
4. Deploy behind TLS 1.2+ reverse proxy and verify `GET /api/v1/ready` shows `pgvector: true` and `redis.connected: true`.
5. Embed `<script src=".../widget.js" data-api-url=".../api/v1" data-company="godase">` on authorized `www.godaseconsultancy.com` pages after updating CSP headers.
