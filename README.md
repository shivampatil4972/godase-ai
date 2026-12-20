# GODASE AI — Intelligent Business Assistant for Godase Consultancy Services

> **Your Business. Understood.**  
> Multilingual (Marathi, Hindi, English) AI business assistant, RAG knowledge engine, conversational project consultant, consent-based lead qualification system, human escalation workflow, and administrative portal built for **Godase Consultancy Services (GCS)**.

> [!NOTE]
> **Prototype Notice:** GODASE AI is an independently developed software prototype prepared for evaluation by the leadership and technical team of Godase Consultancy Services. It is grounded in verified public information from `https://www.godaseconsultancy.com/` and `https://www.godaseconsultancy.com/locations/sangola`, is not officially production-integrated with `godaseconsultancy.com`, and flags unpublished commercial terms (exact pricing, fixed delivery guarantees, etc.) for company confirmation.

---

## Architecture Overview

| Module | Directory | Tech Stack | Purpose |
| :--- | :--- | :--- | :--- |
| **Customer Chat Widget** | `apps/widget` | React 19, TypeScript, Vite, Tailwind CSS, Web Components, Shadow DOM, Lucide | Style-isolated floating widget (`widget.js`) embeddable via `<script>` tag |
| **AI Backend & RAG Engine** | `apps/api` | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, Alembic, pgvector, Redis | Conversation engine, Marathi/Hindi/English NLP, hybrid RAG, consultant, leads, handoff, RBAC API |
| **Admin Dashboard** | `apps/admin` | Next.js 15, TypeScript, Tailwind CSS, Lucide | RBAC-protected console for overview KPIs, leads, conversations, docs, FAQs, handoffs, analytics, settings |
| **Demo Website** | `apps/demo` | Static HTML/CSS/JS | Standalone sample website demonstrating live `widget.js` integration |
| **Knowledge Base** | `knowledge_base/` | Markdown + YAML provenance metadata | Verified GCS company, services, Sangola/Maharashtra locations, industries, FAQs & policy docs |
| **Infrastructure** | `infrastructure/` | Docker, Docker Compose, Nginx, Postgres+pgvector, Redis | Production-compatible containerized deployment |
| **Tests & Evaluations** | `tests/` | Pytest, Vitest, Playwright | Unit, integration, security, E2E tests + 300+ multilingual AI evaluation benchmark |

---

## Quick Start (Local Development or Docker)

### 1. Environment Setup
```bash
cp .env.example .env
# Optional: set GEMINI_API_KEY or OPENAI_API_KEY in .env.
# Without external keys, the backend runs transparently in `local_grounded` RAG mode.
```

### 2. Full Stack via Docker Compose
```bash
docker compose up --build -d
```
Services exposed via Nginx (`http://localhost:8080`):
- Demo Website + Embedded Widget: `http://localhost:8080/`
- Embeddable Script: `http://localhost:8080/widget.js`
- Admin Dashboard: `http://localhost:8080/admin`
- Backend API & OpenAPI Docs: `http://localhost:8080/api/v1/docs`

### 3. Local Development Without Docker
See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for local commands for `apps/api`, `apps/widget`, `apps/admin`, and `apps/demo`.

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
