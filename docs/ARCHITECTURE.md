# GODASE AI — System Architecture

**Product:** GODASE AI — Intelligent Business Assistant for Godase Consultancy Services (GCS)  
**Tagline:** *Your Business. Understood.*  
**Architecture Style:** Modular Monolith with Isolated Embeddable Client Widget & Separate Admin Portal

---

## 1. High-Level Component Architecture

```mermaid
flowchart LR
    Visitor["Website Visitor / Demo Site"] -->|"Embeds <script src='.../widget.js'>"| Widget["Module A: Customer Chat Widget<br/>(React + Vite + Shadow DOM)"]
    Admin["GCS Staff / Admin"] --> AdminUI["Module C: Admin Dashboard<br/>(Next.js + Tailwind + RBAC)"]
    Nginx["Nginx Reverse Proxy"] --> Widget
    Nginx --> AdminUI
    Nginx -->|"/api/v1/*"| API["Module B & D: FastAPI Modular Monolith"]

    subgraph API ["FastAPI Application (Modular Monolith)"]
        direction TB
        ChatEng["AI Conversation & Multilingual Engine<br/>(LangDetect, Intent, Context, Safety)"]
        Consult["AI Project Consultant<br/>(Slot Discovery & Structured Briefs)"]
        LeadEng["Lead Generation & Handoff Engine<br/>(Consent, Priority Rules, Escalation)"]
        RAG["Module D: RAG & Knowledge Pipeline<br/>(Ingest, Clean, Chunk, Embed, Hybrid Search)"]
        Auth["Admin Auth, RBAC, Rate Limit & Audit"]
    end

    API --> PG["PostgreSQL 16 + pgvector<br/>(Relational + Vector + TSVECTOR)"]
    API --> Redis["Redis 7<br/>(Rate Limits, Short-lived Cache)"]
    API -->|"Configured Provider (Optional)"| LLM["OpenAI / Google Gemini API<br/>(or Transparent Local Grounded Engine)"]
```

---

## 2. Logical Module Separation

### Module A: Customer Chat Widget (`apps/widget`)
- Built with **React 19, TypeScript, Vite, Tailwind CSS, Lucide icons**, compiled into a standalone **Web Component (`<godase-chat-widget>`)** using **Shadow DOM** (`attachShadow({ mode: 'open' })`).
- Complete style isolation from any host website (zero CSS leakage into or out of the widget).
- Exposed via an integration script (`widget.js`) configured through `data-api-url`, `data-company`, `data-lang`, `data-demo`, and `data-open` attributes.
- Supports English, Marathi (`मराठी`), and Hindi (`हिंदी`), SSE token streaming, quick replies, retry on error, feedback thumbs, maximize/minimize, keyboard navigation (`Escape`, `Tab`, `Enter`), and interactive Project Brief review + Consent Lead Submission cards.

### Module B: AI Backend & Conversation Engine (`apps/api`)
- **Framework:** Python 3.12, FastAPI, SQLAlchemy 2.x, Pydantic v2, Alembic.
- **Conversation Workflow:**
  1. Input validation & size/rate limit checks + prompt injection scanning.
  2. Language & script detection (`en`, `mr`, `hi`, plus mixed/transliterated Marathi/Hindi).
  3. Intent classification across 9 intents (`company_information`, `service_inquiry`, `solution_discovery`, `project_consultation`, `pricing_inquiry`, `lead_generation`, `human_support`, `general_query`, `out_of_scope`).
  4. Session-isolated conversation context & summary retrieval.
  5. Hybrid RAG retrieval (dense pgvector + BM25/FTS + Reciprocal Rank Fusion + reranking + publication/verification metadata filtering).
  6. Configurable AI Provider (`openai`, `gemini`, or `local_grounded` when external keys are omitted—never pretending an unconfigured provider is connected).
  7. Grounding & safety post-validation (blocking unverified pricing commitments, enforcing prompt-injection boundaries, attaching source attributions).
  8. Persistence + SSE streaming response + structured technical telemetry (`request_id`, latency, tokens, provider, source IDs).

### Module C: Admin Dashboard (`apps/admin`)
- Built with **Next.js (App Router), TypeScript, Tailwind CSS, Lucide icons**.
- Role-Based Access Control (`super_admin`, `manager`, `support_agent`, `knowledge_manager`) enforced by backend JWT + RBAC dependencies on every endpoint.
- Modules: Overview KPIs (derived strictly from DB), Lead Management & CSV Export, Conversation Inspector, Knowledge Document Upload/Reindex/Toggle, Multilingual FAQ Manager, Database-Backed Analytics, Handoff Escalation Queue, Settings, Security Audit Logs (`/audit-logs`), and Admin User Management.

### Module D: Knowledge Management Pipeline (`apps/api/app/rag`)
- Supports Markdown, PDF (`pypdf` with page caps & header validation), DOCX (`python-docx` with XML ZIP size limits), and controlled website URL ingestion (SSRF validation with `follow_redirects=False` hop validation and 2 MB stream cap blocking private/loopback ranges).
- Normalizes text, flags prompt-injection payloads inside ingested documents, deduplicates via SHA-256 content hashes, performs heading-aware semantic chunking with overlap, generates 384-dimensional embeddings (`local_grounded` hash/hybrid or Gemini/OpenAI honoring live Admin `ai_provider` settings), stores chunks & vectors in `pgvector`, and runs SQL `<=>` + `tsvector` candidate filtering on PostgreSQL.

---

## 3. Infrastructure & Deployment (`infrastructure/`)
- **Docker Compose** orchestrating `postgres` (`pgvector/pgvector:pg16`), `redis` (`redis:7-alpine`), `api`, `admin`, `widget-demo`, and `nginx` reverse proxy.
- **Nginx** serves `/widget.js`, `/demo/`, `/admin/`, and proxies `/api/v1/` with SSE buffering disabled and security headers enabled.
- **Isolation of Demo vs Production Data:** All sample demonstration records carry `is_demo = true` and are filtered out of production analytics unless explicitly toggled for demo preview.
