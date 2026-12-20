# GODASE AI — Handover Documentation & Known Limitations

**Project:** GODASE AI — Intelligent Business Assistant for Godase Consultancy Services  
**Prototype Delivery Date:** 2026-12-20  
**Status:** Independently built prototype ready for technical evaluation by GCS leadership.

---

## 1. Handover Inventory
- **Backend API & RAG Engine:** `apps/api/` (FastAPI, SQLAlchemy 2, Alembic, pgvector hybrid retrieval)
- **Customer Chat Widget:** `apps/widget/` (`dist/widget.js` Shadow DOM Web Component)
- **Admin Dashboard:** `apps/admin/` (Next.js App Router + Tailwind + RBAC)
- **Demo Integration Site:** `apps/demo/` (Independent demo HTML embedding `widget.js`)
- **Verified GCS Knowledge Base:** `knowledge_base/` (Company, Services, Industries, Sangola/Maharashtra Locations, FAQs, Policies)
- **Infrastructure:** `docker-compose.yml`, `infrastructure/docker/`, `infrastructure/nginx/nginx.conf`, `.env.example`
- **Documentation:** `docs/GCS_BUSINESS_RESEARCH.md`, `SRS.md`, `ARCHITECTURE.md`, `DATABASE.md`, `API.md`, `SECURITY.md`, `EVALUATION.md`, `DEPLOYMENT.md`, `INTEGRATION.md`, `HANDOVER.md`

---

## 2. Dependency & License Summary
| Component | Key Dependencies | License Category |
| :--- | :--- | :--- |
| Backend (`apps/api`) | FastAPI (MIT), SQLAlchemy (MIT), Pydantic (MIT), psycopg (LGPL-3.0), pgvector (PostgreSQL), Alembic (MIT), PyJWT (MIT), argon2-cffi (MIT), pypdf (BSD-3), python-docx (MIT), rank-bm25 (Apache-2.0), numpy (BSD-3), httpx (BSD-3), redis (MIT) | Permissive OSS / LGPL |
| Widget (`apps/widget`) | React 19 (MIT), Vite (MIT), Tailwind CSS (MIT), Lucide Icons (ISC) | Permissive OSS |
| Admin (`apps/admin`) | Next.js 15 (MIT), React 19 (MIT), Tailwind CSS (MIT), Lucide Icons (ISC) | Permissive OSS |
| Infrastructure | PostgreSQL + pgvector (PostgreSQL License), Redis (BSD-3/RSALv2/SSPLv1), Nginx (2-clause BSD) | Standard Container Images |

---

## 3. Environment & Runtime Constraints Observed During Prototype Verification
1. **External LLM Keys Not Configured in Prototype Environment:** Neither `GEMINI_API_KEY` nor `OPENAI_API_KEY` was present in the test host environment. The backend automatically operated in transparent `local_grounded` RAG mode (`AI_PROVIDER=auto`). Providing a real key in `.env` enables Gemini or OpenAI generation and embeddings without code changes.
2. **Docker Desktop Daemon Unavailable in Non-Interactive Sandbox:** `docker-compose.yml`, `api.Dockerfile`, `widget.Dockerfile`, `admin.Dockerfile`, and `nginx.conf` were authored for PostgreSQL 16 + pgvector + Redis + Nginx, while local pytest/evaluation verification ran against the SQLite test dialect fallback (`PortableVector`/`PortableJSON`) because the Windows Docker Desktop Linux Engine pipe was offline during automated runs. **Action on handover:** Run `docker compose up --build -d` on a Docker host and run `alembic upgrade head` + integration tests against live `pgvector/pgvector:pg16`.
3. **Outbound Handoff Webhook / Email Not Wired:** `HANDOFF_WEBHOOK_URL` defaults to empty; `HandoffRequest` records honestly report `notification_dispatched: false` until GCS configures its real webhook/SMTP relay.
4. **Items Requiring GCS Business Confirmation:** Exact package pricing, binding project timelines, GoOnlineUp™ GA date, registered street address (`falconebiz.com` Medshingi entry vs `godaseconsultancy.com` Pune/Mumbai listing), and official production approval.

---

## 4. Production Adoption Checklist for GCS Technical Team
1. Review and confirm all facts in `docs/GCS_BUSINESS_RESEARCH.md` and `knowledge_base/policies/unverified_and_confirmation_required.md`.
2. Provision production `.env` with strong secrets (`SECRET_KEY`, `POSTGRES_PASSWORD`), `GEMINI_API_KEY` / `OPENAI_API_KEY`, and exact `CORS_ALLOWED_ORIGINS`.
3. Rotate `BOOTSTRAP_ADMIN_EMAIL` / `BOOTSTRAP_ADMIN_PASSWORD` immediately upon first Admin login and create per-staff RBAC accounts.
4. Deploy behind TLS 1.2+ reverse proxy and verify `GET /api/v1/ready` shows `pgvector: true` and `redis.connected: true`.
5. Embed `<script src=".../widget.js" data-api-url=".../api/v1" data-company="godase">` on authorized `www.godaseconsultancy.com` pages after updating CSP headers.
