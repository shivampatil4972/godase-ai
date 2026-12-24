# GODASE AI — Intelligent Business Assistant for Godase Consultancy Services

> **Your Business. Understood.**  
> Multilingual (Marathi, Hindi, English) AI business assistant, Retrieval-Augmented Generation (RAG) knowledge engine, conversational AI project consultant, consent-gated lead management system, human handoff workflow, and RBAC administrative dashboard built for **Godase Consultancy Services (GCS)**.

> [!NOTE]
> **Prototype Notice:** GODASE AI is an independently developed software prototype prepared for evaluation by the leadership and technical team of Godase Consultancy Services. It is grounded in publicly verified information from `https://www.godaseconsultancy.com/` and `https://www.godaseconsultancy.com/locations/sangola`, is not officially production-integrated with `godaseconsultancy.com`, and flags unpublished commercial terms (such as exact package pricing, fixed delivery SLAs, and third-party address records) for official company confirmation.

---

## Overview & Core Capabilities

- **Embeddable Shadow DOM Customer Widget (`apps/widget`):** Style-isolated `<godase-chat-widget>` Web Component bundled to `dist/widget.js`, supporting streaming responses (SSE), EN / मराठी / हिंदी language switching, rich formatted replies, verified source citations, contextual next-step chips, copy/feedback controls, structured brief review cards, and consent-verified enquiry submission.
- **Multilingual AI & Hybrid RAG Engine (`apps/api`):** Detects English, Marathi, Hindi, and transliterated/mixed queries, routes across 9 business intents, expands cross-lingual concepts, retrieves verified GCS documents via pgvector cosine similarity + BM25/TSVECTOR hybrid search with reranking, and operates with configurable **Google Gemini** (`gemini-3.5-flash-lite` + `gemini-embedding-001`), **OpenAI** (`gpt-4o-mini` + `text-embedding-3-small`), or transparent zero-fabrication `local_grounded` mode.
- **AI Project Consultant & Lead Qualification:** Conducts conversational requirement discovery across 11 slots, generates an 11-section **Structured Project Brief** for customer review, obtains explicit DPDP-aligned consent before saving leads, and classifies lead priority (`high` / `medium` / `low`) using deterministic rules.
- **Human Escalation & RBAC Admin Console (`apps/admin`):** Persists human handoff requests with conversation summaries and manages Leads, Conversations, Handoffs, Knowledge Documents (PDF/DOCX upload, website ingestion, reindex, toggle), FAQs, DB-backed Analytics, Settings, and 4 RBAC roles (`super_admin`, `manager`, `support_agent`, `knowledge_manager`) with strict synthetic demo-data isolation.

---

## Architecture & Technology Stack

Modular monolith organized across four integrated layers:

| Module | Directory | Tech Stack | Purpose |
| :--- | :--- | :--- | :--- |
| **Customer Chat Widget** | `apps/widget` | React 19, TypeScript, Vite 6, Tailwind CSS v4, Web Components, Shadow DOM, Lucide | Style-isolated floating assistant (`widget.js`) embeddable via `<script>` |
| **AI Backend & RAG Engine** | `apps/api` | Python 3.12, FastAPI 0.115, SQLAlchemy 2, Pydantic v2, Alembic, pgvector, Redis | Conversation intelligence, multilingual NLP, hybrid RAG, consultant, leads, handoff, RBAC API |
| **Admin Dashboard** | `apps/admin` | Next.js 15, TypeScript, Tailwind CSS v4, Lucide | Role-protected console for overview KPIs, leads, transcripts, KB docs, FAQs, handoffs, analytics |
| **Demo Integration Site** | `apps/demo` | Static HTML / CSS / JS | Standalone demonstration website embedding `widget.js` with `data-demo="true"` isolation |
| **Shared Contracts** | `packages/` | TypeScript interfaces, OpenAPI summary | Shared DTOs (`@godase-ai/shared-types`) and API contract notes |
| **Knowledge Base** | `knowledge_base/` | Markdown + provenance metadata | Grounded GCS company, services, Sangola/Maharashtra locations, industries, FAQs & policy docs |
| **Infrastructure** | `infrastructure/` | Docker, Docker Compose, Nginx, PostgreSQL 16 + `pgvector`, Redis 7 | Multi-service container deployment |
| **Tests & Evaluations** | `tests/` | Pytest, Vitest, Playwright (Chrome), Ruff | Unit, integration, security, E2E browser tests & 345-case AI evaluation benchmark |

---

## Folder Structure

```text
godase-ai/
├── apps/
│   ├── widget/                 # React + Shadow DOM embeddable chatbot (builds dist/widget.js)
│   ├── admin/                  # Next.js 15 RBAC Admin Dashboard (/admin basePath)
│   ├── api/                    # FastAPI modular monolith, Alembic migrations, RAG & AI services
│   └── demo/                   # Standalone demo website showcasing widget.js integration
├── packages/
│   ├── shared-types/           # Shared TypeScript contracts (@godase-ai/shared-types)
│   └── api-contracts/          # API endpoint overview & payloads
├── knowledge_base/             # Verified public GCS docs (company, services, locations, faqs, policies)
├── infrastructure/
│   ├── docker/                 # api/admin/widget Dockerfiles & pgvector init SQL
│   └── nginx/                  # Reverse proxy routing /, /widget.js, /admin, /api/v1
├── tests/
│   ├── unit/                   # Foundation, language, intent, and RAG unit tests
│   ├── integration/            # FastAPI end-to-end API, document upload, lead & handoff workflows
│   ├── security/               # Prompt injection, RBAC, SSRF, upload & rate-limit tests
│   ├── e2e/                    # Headless Chrome Playwright flow from widget -> Admin Dashboard
│   └── evaluations/            # 345-case multilingual & grounding benchmark suite
├── docs/                       # SRS, Architecture, DB ER diagram, Security, Evaluation, Deployment & Handover
├── docker-compose.yml
├── run-all.bat                 # Windows one-click launcher for local API, Admin & Demo servers
├── .env.example                # Environment variable template (safe placeholder defaults)
└── pytest.ini
```

---

## Prerequisites & Installation

- **Docker Stack:** Docker 24+ and Docker Compose v2+
- **Local Development:** Python `3.12` (recommended via `uv`), Node.js `22+` (`npm`), Google Chrome (optional, for Playwright E2E), and PostgreSQL 16 + `pgvector` + Redis 7 (optional; local dev also supports SQLAlchemy's SQLite dialect fallback)

### 1. Environment Setup
```bash
cp .env.example .env
```
Configure `.env` as needed:
- `AI_PROVIDER=auto` (or `gemini` / `openai` / `local_grounded`)
- `GEMINI_API_KEY` (defaults to `gemini-3.5-flash-lite` chat & `gemini-embedding-001` embeddings) or `OPENAI_API_KEY`
- Replace `SECRET_KEY`, `SESSION_TOKEN_SECRET`, `POSTGRES_PASSWORD`, and `BOOTSTRAP_ADMIN_*` before any non-local deployment. **Never commit `.env`.**

### 2. Install Dependencies (Local Development)
```bash
uv venv apps/api/.venv --python 3.12
uv pip install --python apps/api/.venv/Scripts/python.exe -e "apps/api[dev]"
npm install
```

---

## Running the Application

### Option A: Docker Compose (Recommended for Full Stack with `pgvector` & Redis)
```bash
docker compose up --build -d
```
Exposed via Nginx at `http://localhost:8080`:
- Demo Website + Widget: `http://localhost:8080/`
- Embeddable Widget Script: `http://localhost:8080/widget.js`
- Admin Dashboard: `http://localhost:8080/admin/login`
- OpenAPI Docs: `http://localhost:8080/api/v1/docs`

### Option B: Local Services Separately

1. **Backend API (`http://localhost:8000`):**
   ```bash
   # If using PostgreSQL, run migrations first:
   # alembic -c apps/api/alembic.ini upgrade head
   apps/api/.venv/Scripts/uvicorn.exe app.main:app --app-dir apps/api --host 127.0.0.1 --port 8000
   ```
2. **Customer Chat Widget (`apps/widget`):**
   ```bash
   npm --workspace=@godase-ai/widget run build
   # Development mode:
   npm --workspace=@godase-ai/widget run dev
   ```
3. **Admin Dashboard (`http://localhost:3000/admin/login`):**
   ```bash
   npm --workspace=@godase-ai/admin run build
   npm --workspace=@godase-ai/admin run start
   ```
4. **Demo Site (`http://localhost:4173/` on Windows) or All-in-One Launcher:**
   Double-click `run-all.bat` on Windows to build missing bundles, sync `dist/widget.js` to `apps/demo/dist/widget.js`, start API (`8000`), Admin (`3000`), and Demo (`4173`), and open the browser.

---

## Testing & Verification

```bash
# Backend static lint check
apps/api/.venv/Scripts/ruff.exe check apps/api/app

# Unit, Integration, Security & 345-Case AI Evaluation Suite
apps/api/.venv/Scripts/pytest.exe tests/unit tests/integration tests/security tests/evaluations -v

# Widget unit tests (Vitest)
npm --workspace=@godase-ai/widget run test

# Full Browser E2E (Chrome: Demo Widget -> Consultation -> Lead & Handoff -> Admin Dashboard)
apps/api/.venv/Scripts/pytest.exe tests/e2e/test_end_to_end_demo.py -v
```
See [TESTING_REPORT.md](docs/TESTING_REPORT.md) and [EVALUATION.md](docs/EVALUATION.md) for measured verification results.

---

## API Documentation Overview (`/api/v1`)

Interactive Swagger/OpenAPI docs are available at `/api/v1/docs` (`GET /api/v1/health`, `GET /api/v1/ready`):

- **Customer Endpoints:** `GET /config/widget`, `POST /chat/sessions`, `POST /chat/messages` (supports SSE streaming), `GET /chat/sessions/{id}/messages`, `POST /leads`, `POST /handoff`, `POST /feedback`
- **Admin Endpoints (Bearer JWT + RBAC):** `POST /admin/auth/login`, `POST /admin/auth/logout`, `GET /admin/dashboard`, `GET|PATCH /admin/leads`, `GET /admin/conversations`, `GET|POST /admin/handoffs`, `GET|POST|PATCH|DELETE /admin/documents` & `/reindex`, `CRUD /admin/faqs`, `GET /admin/analytics`, `GET|PATCH /admin/settings`, `GET|POST /admin/users`

Full endpoint schemas are documented in [API.md](docs/API.md).

---

## Security & Privacy Notes

- **Secrets Isolation:** Model API keys (`GEMINI_API_KEY`, `OPENAI_API_KEY`) are server-side only, transmitted to Google Gemini via the `x-goog-api-key` header (never query params), redacted from structured logs, and excluded from Git and frontend bundles.
- **Data Governance:** Synthetic demo records (`is_demo=true`) are isolated from production KPIs and queues unless explicitly toggled in the Admin console. Lead persistence requires explicit DPDP consent.
- **Application Protections:** Argon2 password hashing, JWT authentication with logout token revocation, 4-role RBAC enforcement, SSRF private/metadata IP blocking on website ingestion, file upload validation, rate limiting, prompt injection defense, and strict session isolation. See [SECURITY.md](docs/SECURITY.md).

---

## Documentation Index
- [GCS Business Research & Fact Verification](docs/GCS_BUSINESS_RESEARCH.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Software Requirements Specification (SRS)](docs/SRS.md)
- [Database Design & ER Diagram](docs/DATABASE.md)
- [API Reference](docs/API.md)
- [Security & Privacy Architecture](docs/SECURITY.md)
- [Widget Integration Guide](docs/INTEGRATION.md)
- [AI Evaluation Methodology & Report](docs/EVALUATION.md)
- [Verification & Testing Report](docs/TESTING_REPORT.md)
- [Deployment, Backup & Restore Guide](docs/DEPLOYMENT.md)
- [Handover & Known Limitations](docs/HANDOVER.md)
