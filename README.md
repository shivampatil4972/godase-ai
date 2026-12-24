<div align="center">

# GODASE AI

### Intelligent Business Assistant for Godase Consultancy Services (GCS)

**Your Business. Understood.**

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI 0.115](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React-19-20232A?style=flat-square&logo=react&logoColor=61DAFB)
![Next.js 15](https://img.shields.io/badge/Next.js-15-000000?style=flat-square&logo=nextdotjs&logoColor=white)
![PostgreSQL 16 + pgvector](https://img.shields.io/badge/PostgreSQL_16-pgvector-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Languages](https://img.shields.io/badge/Multilingual-EN_%C2%B7_%E0%A4%AE%E0%A4%B0%E0%A4%BE%E0%A4%A0%E0%A5%80_%C2%B7_%E0%A4%B9%E0%A4%BF%E0%A4%82%E0%A4%A6%E0%A5%80-00798C?style=flat-square)
![Visibility](https://img.shields.io/badge/Status-Private_Prototype-FCC53D?style=flat-square)

</div>

> [!NOTE]
> **Prototype Notice:** **GODASE AI** is an independently developed prototype created for evaluation by the leadership and technical team of **Godase Consultancy Services (GCS)**. Verified facts originate from [`https://www.godaseconsultancy.com/`](https://www.godaseconsultancy.com/) and [`https://www.godaseconsultancy.com/locations/sangola`](https://www.godaseconsultancy.com/locations/sangola). It is **not** officially integrated into the live GCS production website, and unpublished commercial items (exact package pricing, fixed delivery SLAs, GoOnlineUp™ GA timing, and third-party directory address records) are explicitly flagged for company confirmation in [`knowledge_base/policies/unverified_and_confirmation_required.md`](knowledge_base/policies/unverified_and_confirmation_required.md).

---

## Table of Contents

- [Project Description](#project-description)
- [Project Objectives](#project-objectives)
- [Key Features](#key-features)
- [Product Screenshots](#product-screenshots)
- [Product Modules](#product-modules)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Application Workflow](#application-workflow)
- [AI and RAG Architecture](#ai-and-rag-architecture)
- [Multilingual Capabilities](#multilingual-capabilities)
- [Database Design](#database-design)
- [API Documentation](#api-documentation)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Setup](#environment-setup)
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Testing & Evaluation](#testing--evaluation)
- [Security & Privacy](#security--privacy)
- [Demo Environment](#demo-environment)
- [Roadmap](#roadmap)
- [Known Limitations](#known-limitations)
- [Contributing](#contributing)
- [License & Acknowledgements](#license--acknowledgements)

---

## Project Description

**GODASE AI** is an end-to-end multilingual customer engagement, Retrieval-Augmented Generation (RAG), project scoping, and lead management platform built for **Godase Consultancy Services (GCS)**. Instead of a generic static FAQ widget, it delivers a style-isolated embeddable Web Component widget backed by a FastAPI modular monolith, hybrid PostgreSQL/`pgvector` + `tsvector` knowledge engine, conversational AI project consultant, explicit consent-gated lead capture, human escalation queues, and an RBAC-protected Next.js Administrative Dashboard.

---

## Project Objectives

1. Engage website visitors natively in **English**, **Marathi (`मराठी`)**, **Hindi (`हिंदी`)**, and transliterated mixed queries.
2. Answer questions strictly from curated, citation-backed company knowledge without fabricating pricing, timelines, or policies.
3. Guide prospects through conversational project discovery to generate reviewable **11-section Structured Project Briefs**.
4. Capture **DPDP-conscious, consent-verified business leads** classified transparently as `high`, `medium`, or `low` priority.
5. Trigger reliable **Human Support Handoffs** for pricing requests, custom quotes, low-confidence queries, or direct staff escalations.
6. Empower GCS teams via an **RBAC Admin Console** with strict **synthetic demo vs. production data isolation** and full audit logging.

---

## Key Features

- **Embeddable Shadow DOM Widget (`widget.js`):** Drop-in `<godase-chat-widget>` Web Component isolated via `attachShadow({ mode: "open" })`, SSE token streaming, quick replies, retry without duplicate user bubbles, keyboard accessibility, feedback controls, and mobile responsiveness.
- **9-Intent Multilingual Conversation Engine:** Automatic script/lexicon detection across EN/MR/HI + Hinglish/Marathi transliteration, context window retention, follow-up comprehension, and abstention when evidence is missing.
- **Hybrid Knowledge Pipeline:** Supports Markdown, PDF (magic header & page limits), DOCX (XML ZIP bomb guards), and SSRF-hardened website URL ingestion (`follow_redirects=False` hop validation) with SHA-256 deduplication, versioned reindexing, and citation attribution.
- **AI Project Consultant & Lead Engine:** Gathers 11 discovery attributes conversationally, builds a customer-reviewable Structured Project Brief, enforces DB + API `consent_given = true`, normalizes Indian 10-digit phones for 24-hour deduplication, and logs consent timestamps.
- **Admin Dashboard & Audit Trail:** Executive KPIs, searchable/filterable Lead CRM + formula-safe CSV export, Conversation Transcript Inspector, Escalation Queue, Knowledge Base + FAQ Managers, DB-backed Analytics, Platform Settings, RBAC Admin User Management (`super_admin`, `manager`, `support_agent`, `knowledge_manager`), and immutable Security Audit Logs (`/admin/audit-logs`).

---

## Product Screenshots

All screenshots below were captured directly from the live application running Chrome (`1366x860`) via Playwright after all repository improvements. Synthetic demonstration records are visibly tagged `[DEMO]`.

### Customer Chat Widget (`apps/widget` inside `apps/demo`)

| Welcome & EN/MR/HI Controls | Grounded Marathi Q&A + Verified Sources |
| :---: | :---: |
| ![GODASE AI Customer Widget Welcome Screen](docs/screenshots/widget/widget-welcome.png) | ![Multilingual Response with Verified GCS Source Citations](docs/screenshots/widget/widget-multilingual-sources.png) |
| *Shadow DOM floating widget isolated cleanly over the Demo Host page with EN / मराठी / हिंदी switcher and starter prompts.* | *Cross-lingual retrieval answering a Marathi Sangola agribusiness query with clickable verified GCS knowledge chips.* |

| 11-Section Structured Project Brief | Explicit Consent Lead Capture |
| :---: | :---: |
| ![Structured Project Brief Card](docs/screenshots/widget/widget-project-brief.png) | ![Consent-Gated Lead Submission Form](docs/screenshots/widget/widget-lead-consent.png) |
| *Conversational consultation brief highlighting functional requirements, technical notes, integrations, and confirmation banners.* | *Enquiry form mapping the consultation service category cleanly and requiring explicit visitor consent prior to submission.* |

### Admin Dashboard (`apps/admin`)

| Executive Overview KPIs | Lead Management & Transcript View |
| :---: | :---: |
| ![Admin Executive Overview](docs/screenshots/admin/admin-overview.png) | ![Admin Lead Detail and Conversation Transcript](docs/screenshots/admin/admin-leads.png) |
| *Real database KPIs across conversations, visitors, leads, conversion rate, handoffs, and isolated Demo toggle.* | *Filterable leads table, CSV export, status/priority workflow, project brief breakdown, and linked conversation history.* |

| Human Escalation Queue | Knowledge Management Pipeline |
| :---: | :---: |
| ![Admin Human Escalation Queue](docs/screenshots/admin/admin-handoffs.png) | ![Admin Knowledge Base Management](docs/screenshots/admin/admin-knowledge.png) |
| *Escalation queue displaying customer summary, status workflow, and transparent outbound webhook delivery state.* | *PDF/DOCX upload, SSRF-guarded URL crawler, verification statuses, chunk counts, versioned reindex, and active toggles.* |

---

## Product Modules

1. **Module A — Customer Chat Widget (`apps/widget`):** React 19 + TypeScript + Vite 6 + Tailwind v4 compiled into `dist/widget.js` (`305.66 kB` / `91.41 kB` gzip) as a Shadow DOM Custom Element with smooth anchor-scrolling for brief and consent cards.
2. **Module B — AI Backend & Conversation Engine (`apps/api`):** FastAPI modular monolith orchestrating validation, language detection, intent classification, hybrid RAG retrieval, project consultation, lead/handoff persistence, SSE streaming, rate limiting, and RBAC auth.
3. **Module C — Admin Dashboard (`apps/admin`):** Next.js 15 App Router UI with role-aware routes, audit logs viewer, analytics time windows, settings persistence, and synthetic-vs-production isolation.
4. **Module D — Knowledge Management Pipeline (`apps/api/app/rag`):** Document parsing, text normalization, prompt-injection detection, overlapping chunking, 384-dim multilingual embeddings (`local_grounded`, Gemini, or OpenAI), and pgvector/tsvector retrieval.

---

## System Architecture

```mermaid
flowchart LR
    Visitor["Website Visitor / Demo Site"] -->|"Embeds widget.js (Shadow DOM)"| Widget["Module A: Customer Chat Widget<br/>(React 19 + Vite 6 + Tailwind v4)"]
    Admin["GCS Admin / Staff"] --> AdminUI["Module C: Admin Dashboard<br/>(Next.js 15 + TypeScript + RBAC)"]
    Nginx["Nginx Reverse Proxy (:8080)"] --> Widget
    Nginx --> AdminUI
    Nginx -->|"/api/v1/*"| API["Module B & D: FastAPI Modular Monolith (:8000)"]

    subgraph API ["FastAPI Application"]
        direction TB
        Chat["AI Conversation & Multilingual Engine"]
        Consult["Project Consultant & Brief Generator"]
        Leads["Lead Qualification & Handoff Workflows"]
        RAG["Knowledge Pipeline (Chunk, Embed, Hybrid Search)"]
        Sec["JWT + Redis Revocation, RBAC, Rate Limit & Audit"]
    end

    API --> DB["PostgreSQL 16 + pgvector<br/>(HNSW Vectors + TSVECTOR + Audit)"]
    API --> Redis["Redis 7<br/>(JWT Revocation + Rate Limit)"]
    API -->|"Configurable AI_PROVIDER"| LLM["Google Gemini / OpenAI API<br/>(or Offline local_grounded)"]
```

Full architectural design details reside in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Technology Stack

| Layer | Technologies & Verified Versions |
| :--- | :--- |
| **Customer Chat Widget** | React `^19.0.0`, TypeScript `^5.7.2`, Vite `^6.0.6`, Tailwind CSS `^4.0.0`, Web Components + Shadow DOM, Lucide `^0.469.0`, Vitest `^2.1.8` |
| **Admin Dashboard** | Next.js `^15.1.6` (`15.5.31` runtime), React `^19.0.0`, TypeScript `^5.7.2`, Tailwind CSS `^4.0.0`, Lucide `^0.469.0` |
| **Backend API** | Python `3.12`, FastAPI `0.115.6`, SQLAlchemy `2.0.36`, Pydantic `2.10.4`, Alembic `1.14.0`, `psycopg` `3.2.3`, `pgvector` `0.3.6`, PyJWT `2.10.1`, `argon2-cffi` `23.1.0` |
| **RAG & Document Parsing** | `pypdf` `5.1.0`, `python-docx` `1.1.2`, `beautifulsoup4` `4.12.3`, `rank-bm25` `0.2.2`, `numpy` `2.2.1`, `httpx` `0.28.1` |
| **AI Providers** | Google Gemini API (`gemini-3.5-flash-lite` + `gemini-embedding-001`), OpenAI API (`gpt-4o-mini` + `text-embedding-3-small`), offline deterministic `local_grounded` engine |
| **Databases & Caching** | PostgreSQL 16 + `pgvector` (with SQLite dialect fallback for offline tests), Redis 7 (`redis` `5.2.1`) |
| **Infrastructure & QA** | Docker, Docker Compose, Nginx, Ruff `0.8.4`, Pytest `8.3.4`, Playwright (Chrome), GitHub Actions |

---

## Project Structure

```text
GCS_Ai_ASSIST/
├── apps/
│   ├── widget/                   # React + Shadow DOM chatbot widget (dist/widget.js)
│   ├── admin/                    # Next.js 15 App Router RBAC Admin Console (/admin)
│   ├── api/                      # FastAPI backend, Alembic (0001 + 0002), AI/RAG services
│   └── demo/                     # Standalone static host demo integrating widget.js
├── packages/
│   ├── shared-types/             # Shared TypeScript interfaces (@godase-ai/shared-types)
│   └── api-contracts/            # OpenAPI summary contracts
├── knowledge_base/               # Curated company, services, Sangola, FAQ & policy markdowns
├── infrastructure/
│   ├── docker/                   # api/admin/widget Dockerfiles + pgvector init-db.sql
│   └── nginx/                    # Nginx reverse proxy routing & security headers
├── tests/
│   ├── unit/                     # Language detection, intents, config & RAG unit tests
│   ├── integration/              # API workflows: SSE chat, consultation, leads, KB & retention
│   ├── security/                 # Prompt injection, RBAC, SSRF, CSV injection, uploads, limits
│   ├── evaluations/              # 345-case multilingual & grounding benchmark suite
│   └── e2e/                      # Full Playwright Chrome flow (Demo Widget -> Admin)
├── docs/                         # Technical documentation, audit reports & verified screenshots
├── .github/                      # GitHub Actions CI workflow, PR & Issue templates
├── .dockerignore
├── .env.example
├── CONTRIBUTING.md
├── docker-compose.yml
├── run-all.bat                   # Windows one-click launcher (API :8000, Admin :3000, Demo :4173)
└── pytest.ini
```

---

## Application Workflow

```mermaid
sequenceDiagram
    actor Visitor
    participant Widget as Chat Widget (Shadow DOM)
    participant API as FastAPI + AI Engine
    participant RAG as Hybrid RAG (pgvector + BM25)
    participant DB as PostgreSQL / SQLite
    participant Admin as Admin Dashboard

    Visitor->>Widget: Sends message (EN / MR / HI / Transliterated)
    Widget->>API: POST /api/v1/chat/messages (SSE stream)
    API->>API: Input guard + Language detect + 9-Intent router
    API->>RAG: Cross-lingual query + Vector + Keyword search + Rerank
    RAG-->>API: Verified passages + source URLs + verification status
    API->>API: Generate grounded response / update 11-slot Project Brief
    API->>DB: Persist user + assistant messages (isolated by session_id)
    API-->>Widget: Stream tokens + metadata + ProjectBriefCard (if ready)
    Visitor->>Widget: Reviews Brief & checks DPDP Consent
    Widget->>API: POST /api/v1/leads (consent_given = true)
    API->>DB: Persist Lead (dedup phone/email, HIGH/MEDIUM/LOW rules)
    Admin->>API: Inspect Leads, Transcripts, Handoffs & Audit Logs (JWT + RBAC)
```

---

## AI and RAG Architecture

1. **Ingestion (`apps/api/app/rag/extractor.py` & `pipeline.py`):** Validates MIME/extensions and binary magic bytes (`.pdf`, `.docx`, `.md`, `.txt`), blocks internal/loopback SSRF & redirects on URL sources, flags untrusted prompt-injection strings, normalizes content, checks SHA-256 hashes, chunks with heading context and overlap, and produces 384-dimensional embeddings (`local_grounded` hashed/semantic hybrid, Gemini, or OpenAI honoring Admin DB overrides).
2. **Hybrid Retrieval (`pipeline.py`):** On PostgreSQL, pre-filters candidates in SQL using `pgvector` `<=>` cosine distance combined with `tsvector` FTS (`GIN`) before fusion and reranking (`<= 1.0` normalized score); falls back seamlessly on SQLite for offline tests.
3. **Consultation & Grounding (`ai/consultant.py`, `ai/engine.py`):** Collects business overview, current workflows, pain points, target features, integrations, expected user count, and timeline conversationally, never fabricating pricing or fixed SLAs (automatically recommending human handoff on `pricing_inquiry`).

---

## Multilingual Capabilities

- **Supported Languages:** English (`en`), Marathi (`mr` / Devanagari), Hindi (`hi` / Devanagari), mixed code-switched inputs, and common transliterated Marathi/Hindi phrases (`kasa`, `banvaychi`, `website pahije`, `daamb`, `sheti`, `kitna`, etc.).
- **Cross-Lingual Retrieval:** `expand_cross_lingual_query` augments Marathi/Hindi queries with canonical English technology and business domain terms so curated English knowledge documents retrieve accurately alongside regional FAQs.
- **Evaluated Accuracy Boundaries:** Measured transparently across `345` manually structured cases in [docs/EVALUATION.md](docs/EVALUATION.md). Offline `local_grounded` evaluation achieves **99.13% overall (`342/345`)**, **100.0%** groundedness, **100.0%** retrieval relevance, **100.0%** Hindi (`35/35`), **100.0%** mixed transliterated (`30/30`), **100.0%** follow-up (`20/20`), **96.7%** project consultation (`29/30`), and **94.3%** Marathi (`33/35`) after excluding Devanagari danda punctuation (`।`/`॥`) during tokenization and removing ambiguous English words (`have`, `marathi`, `hindi`) from Romanized markers.

---

## Database Design

Normalized schema managed via SQLAlchemy 2.x and Alembic (`0001_initial_schema` → `0002_index_parity`), using UUIDv4 primary keys and UTC timestamps across core entities:

- **Tables:** `admin_users`, `chat_sessions`, `chat_messages`, `leads`, `services`, `knowledge_documents`, `knowledge_chunks`, `faqs`, `handoff_requests`, `chat_feedback`, `audit_logs`, `system_settings`.
- **Integrity & Indexes:** DB `CHECK` constraints enforce `leads.consent_given = true`, valid lead priorities/statuses, handoff statuses, and knowledge verification statuses (`verified`, `company_submitted`, `confirmation_required`, `draft`). Migration `0002_index_parity` aligns all 27 secondary indexes.
- **ER Diagram & Retention Policy:** See [docs/DATABASE.md](docs/DATABASE.md).

---

## API Documentation

Base URL: `/api/v1` (Interactive OpenAPI Swagger UI at `/api/v1/docs`):

- **Public / Widget:** `GET /health`, `GET /ready`, `GET /config/widget`, `POST /chat/sessions`, `POST /chat/messages` (JSON or SSE), `GET /chat/sessions/{id}/messages`, `POST /chat/sessions/{id}/reset`, `POST /leads`, `POST /handoff`, `POST /feedback`.
- **Admin (Bearer JWT + RBAC):** `POST /admin/auth/login`, `POST /admin/auth/logout`, `GET /admin/auth/me`, `GET /admin/dashboard`, `GET|PATCH /admin/leads`, `GET /admin/leads/{id}`, `GET /admin/leads/export`, `GET /admin/conversations`, `GET /admin/conversations/{id}`, `GET|PATCH /admin/handoffs`, `GET|POST|PATCH|DELETE /admin/documents` & `/website` & `/{id}/reindex`, `CRUD /admin/faqs`, `GET /admin/analytics`, `GET|PATCH /admin/settings`, `GET|POST|PATCH /admin/users`, `POST /admin/retention/purge`, `GET /admin/audit-logs`.

Complete endpoint specs are documented in [docs/API.md](docs/API.md).

---

## Prerequisites

- **For Full Container Stack:** Docker `24+` and Docker Compose `v2+`
- **For Local Development:** Python `3.12` (`uv` recommended), Node.js `22+` (`npm`), Google Chrome (for headless E2E tests), and optionally PostgreSQL `16` + `pgvector` + Redis `7` (local dev falls back cleanly to SQLite + memory rate limiter when Postgres/Redis are absent)

---

## Installation

```bash
# 1. Create Python virtual environment and install backend + test dependencies
uv venv apps/api/.venv --python 3.12
uv pip install --python apps/api/.venv/Scripts/python.exe -e "apps/api[dev]"

# 2. Install frontend workspace dependencies (@godase-ai/widget, @godase-ai/admin, shared-types)
npm install
```

*(On Linux/macOS replace `.venv/Scripts/` with `.venv/bin/`.)*

---

## Environment Setup

```bash
cp .env.example .env
```

Review `.env` before running:
- `APP_ENV`: `development` or `production` (`production` enforces non-placeholder secrets and disables demo seeding unless explicitly overridden).
- `AI_PROVIDER`: `auto`, `gemini`, `openai`, or `local_grounded`.
- `GEMINI_API_KEY` / `OPENAI_API_KEY`: Optional server-side API keys (never put keys in frontend env vars).
- `CORS_ALLOWED_ORIGINS`: Comma-separated allowed origins (includes `http://localhost:4173`, `http://127.0.0.1:4173`, `http://localhost:3000`, `http://127.0.0.1:3000` for local preview).
- `SECRET_KEY`, `SESSION_TOKEN_SECRET`, `POSTGRES_PASSWORD`, `BOOTSTRAP_ADMIN_*`: Rotate immediately prior to any shared or production environment.

---

## Local Development

```bash
# 1. Run Alembic migrations (required when using PostgreSQL; optional for auto-created SQLite dev DB)
alembic -c apps/api/alembic.ini upgrade head

# 2. Start Backend API (:8000)
apps/api/.venv/Scripts/uvicorn.exe app.main:app --app-dir apps/api --host 127.0.0.1 --port 8000

# 3. Build Shadow DOM Widget (dist/widget.js) and copy to Demo host
npm --workspace=@godase-ai/widget run build

# 4. Build and start Admin Dashboard (:3000)
npm --workspace=@godase-ai/admin run build
npm --workspace=@godase-ai/admin run start
```

On Windows, double-clicking [`run-all.bat`](run-all.bat) automates missing bundle builds, syncs `widget.js` to `apps/demo/dist/widget.js`, starts API (`8000`), Admin (`3000`), and Demo (`4173`), and launches the browser.

---

## Docker Deployment

```bash
docker compose up --build -d
docker compose exec api alembic upgrade head
curl -fsS http://localhost:8080/api/v1/ready
```

Nginx exposes:
- **Demo Host & Widget Embed:** `http://localhost:8080/`
- **Standalone Embed Bundle:** `http://localhost:8080/widget.js`
- **Admin Dashboard:** `http://localhost:8080/admin/login`
- **Swagger OpenAPI Docs:** `http://localhost:8080/api/v1/docs`

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for backup (`pg_dump`), restore (`pg_restore`), non-root container details, and TLS termination guidance.

---

## Testing & Evaluation

All commands below were executed on **2026-12-24** against `improve/repository-quality` and exited `0` (offline suites ran against isolated SQLite DBs with `AI_PROVIDER=local_grounded`):

```bash
# Backend Ruff lint
apps/api/.venv/Scripts/ruff.exe check apps/api/app
# -> All checks passed!

# Unit (8), Integration (6), Security (8) & 345-Case AI Evaluation (1)
apps/api/.venv/Scripts/pytest.exe tests/unit tests/integration tests/security tests/evaluations -v
# -> 23 passed in 66.12s | AI Evaluation: 342/345 (99.13%) | 0 prompt-injection bypasses | 0 cross-session leaks

# Widget Unit Tests & Production Build
npm --workspace=@godase-ai/widget run test     # 3/3 passed (Vitest)
npm --workspace=@godase-ai/widget run build    # dist/widget.js 305.66 kB (gzip 91.41 kB)

# Admin Unit Tests, Typecheck & Production Build
npm --workspace=@godase-ai/admin run test      # 4/4 passed (Vitest)
npm --workspace=@godase-ai/admin run lint      # tsc --noEmit passed
npm --workspace=@godase-ai/admin run build     # Next.js 15.5.31, 14/14 routes built

# Full Chrome Browser E2E
apps/api/.venv/Scripts/pytest.exe tests/e2e/test_end_to_end_demo.py -v
# -> 1 passed in 32.92s
```

Full test breakdown and empirical AI metrics are published in [docs/TESTING_REPORT.md](docs/TESTING_REPORT.md) and [docs/EVALUATION.md](docs/EVALUATION.md).

---

## Security & Privacy

- **Zero Client Secrets:** AI keys, JWT secrets, and database URLs stay server-side; `.env` is excluded from Git and Docker images.
- **Auth & RBAC:** Argon2 password hashing, Redis-revoked JWT `jti` tokens, role permissions enforced in FastAPI dependencies, self-lockout/self-demotion guards, and full audit logging (`/admin/audit-logs`).
- **Injection & Upload Defenses:** Prompt-injection guards on chat and ingested documents, parameterized SQLAlchemy ORM queries, CSV formula neutralization (`=`, `+`, `-`, `@` prefixed with `'`), SSRF redirect hop blocking (`follow_redirects=False`) + private IP filtering, PDF/DOCX binary validation, and IPv4 `/24` + IPv6 `/48` masking.

See [docs/SECURITY.md](docs/SECURITY.md) and [docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md).

---

## Demo Environment

`apps/demo/index.html` demonstrates standalone Shadow DOM integration with zero modification to the live GCS domain:

```html
<script
  src="/widget.js"
  data-api-url="/api/v1"
  data-company="godase"
  data-lang="en"
  data-demo="true">
</script>
```

Setting `data-demo="true"` tags generated demo sessions, leads, and handoff records with `is_demo = true`, isolating them cleanly from production KPIs until staff explicitly toggle `Include Synthetic Demo Records` in the Admin Dashboard. Integration details are in [docs/INTEGRATION.md](docs/INTEGRATION.md).

---

## Roadmap

- Execute full multi-container Docker Compose verification against live PostgreSQL 16 + `pgvector` HNSW indexes and Redis 7 on a Linux/Docker deployment host.
- Connect an authenticated `HANDOFF_WEBHOOK_URL` / SMTP relay for real-time team escalation notifications.
- Incorporate GCS management feedback on items flagged in [`knowledge_base/policies/unverified_and_confirmation_required.md`](knowledge_base/policies/unverified_and_confirmation_required.md).
- Tune Marathi vs. Hindi Devanagari heuristic disambiguation for short shared-vocabulary queries.

---

## Known Limitations

1. **Docker Compose Live Stack Not Verified Locally:** `dockerDesktopLinuxEngine` was offline on the Windows development host during this audit; container execution against live PostgreSQL + `pgvector` + Redis awaits a Docker-enabled host.
2. **Offline Evaluation Mode:** Automated CI & evaluation benchmarks run under `local_grounded` mode (`342/345` = `99.13%`) so suites remain deterministic without external API credentials; live Gemini/OpenAI 345-case batch scoring awaits external quota run.
3. **Outbound Escalation Notification Disabled by Default:** `HANDOFF_WEBHOOK_URL` is unset by default, so escalation cards accurately show `Not configured (Dashboard Queue Only)` until configured.
4. **Commercial Confirmations Pending:** Package pricing tiers, binding SLA delivery schedules, and verified street address reconciliation require GCS sign-off.

---

## Contributing

Contributions follow the branch, security, and verification standards documented in [CONTRIBUTING.md](CONTRIBUTING.md) and our [Pull Request Template](.github/PULL_REQUEST_TEMPLATE.md). All automated CI checks run on GitHub Actions via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

---

## License & Acknowledgements

- **Repository Visibility & License:** Private / Proprietary Prototype prepared for **Godase Consultancy Services (GCS)**. No open-source license has been published; unauthorized redistribution is not permitted.
- **Documentation Index:** [PROJECT_AUDIT.md](docs/PROJECT_AUDIT.md) · [GCS_REQUIREMENTS_COMPLIANCE.md](docs/GCS_REQUIREMENTS_COMPLIANCE.md) · [GCS_BUSINESS_RESEARCH.md](docs/GCS_BUSINESS_RESEARCH.md) · [SRS.md](docs/SRS.md) · [ARCHITECTURE.md](docs/ARCHITECTURE.md) · [DATABASE.md](docs/DATABASE.md) · [API.md](docs/API.md) · [SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md) · [EVALUATION.md](docs/EVALUATION.md) · [TESTING_REPORT.md](docs/TESTING_REPORT.md) · [DEPLOYMENT.md](docs/DEPLOYMENT.md) · [INTEGRATION.md](docs/INTEGRATION.md) · [HANDOVER.md](docs/HANDOVER.md) · [IMPROVEMENT_SUMMARY.md](docs/IMPROVEMENT_SUMMARY.md)
