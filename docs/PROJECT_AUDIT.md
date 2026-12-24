# GODASE AI — Complete Repository Engineering Audit

**Audit Date:** 2026-12-24  
**Repository:** `https://github.com/shivampatil4972/godase-ai` (`improve/repository-quality` branched from `main`)  
**Scope:** End-to-end inspection of `apps/api`, `apps/widget`, `apps/admin`, `apps/demo`, `packages/`, `knowledge_base/`, `infrastructure/`, `tests/`, `docs/`, CI/CD configuration, and environment/build tooling.

---

## 1. Existing Architecture Summary

GODASE AI is organized as a modular-monolith monorepo with four core runtime components:
- **`apps/api` (FastAPI + SQLAlchemy 2 + Pydantic v2 + Alembic):** Exposes `/api/v1` public customer endpoints (`health`, `config/widget`, `chat`, `leads`, `handoff`, `feedback`) and RBAC-protected `/api/v1/admin/*` endpoints. Contains multilingual NLP (`en`/`mr`/`hi`), regex/keyword intent classification, RAG ingestion (`pypdf`, `python-docx`, `BeautifulSoup`), hybrid retrieval (`cosine_similarity` + `BM25Okapi`), AI Project Consultant state machine, lead engine, handoff logger, and DB-backed analytics.
- **`apps/widget` (React 19 + TypeScript + Vite 6 + Tailwind v4):** Compiles a Shadow DOM Web Component (`<godase-chat-widget>`) into `dist/widget.js`, exposing `<script data-api-url ...>` auto-mount embedding with markdown rendering, source citations, contextual chips, brief review card, and DPDP consent lead form.
- **`apps/admin` (Next.js 15 + TypeScript + Tailwind v4):** Standalone admin console (`basePath: "/admin"`) implementing login and 9 pages (`Overview`, `Leads`, `Conversations`, `Handoffs`, `Knowledge Base`, `FAQs`, `Analytics`, `Settings`, `Admin Users`).
- **`apps/demo`:** Static HTML integration page showcasing `widget.js` with `data-demo="true"` synthetic record isolation.

---

## 2. Implemented Features (Verified in Code)

- **Widget Embedding & UI:** Shadow DOM style isolation, EN/MR/HI language toggle, welcome messages, suggested questions, project discovery bar, 11-section structured brief preview, DPDP consent gate, copy & thumbs feedback, SSE consumption.
- **Backend Core Workflows:** Multilingual language detection (Devanagari Marathi vs. Hindi heuristics + transliterated cues), 9 intents, cross-lingual expansion, RAG ingestion (PDF/DOCX/MD/URL) with SHA-256 deduplication, lead deduplication & priority classification (`high`/`medium`/`low`), handoff record creation, Argon2 password hashing, JWT login/RBAC decorators, masked IP audit logging.
- **Testing & Evaluation Foundation:** Unit, integration, security, Playwright Chrome E2E, Vitest widget tests, and 345-case evaluation dataset (`tests/evaluations/`).

---

## 3. Partially Implemented Features & Disconnected Wiring

| Area | Finding & Exact Location |
| :--- | :--- |
| **Docker Runtime Paths** | `apps/api/app/core/config.py:7` and `apps/api/app/services/seed.py:193` use `Path(__file__).resolve().parents[4]`, which raises `IndexError` inside `infrastructure/docker/api.Dockerfile` (`/app/app/...` only has 3 parents). |
| **Docker Admin Build** | `infrastructure/docker/admin.Dockerfile:18` runs `COPY .../apps/admin/public`, which fails because `apps/admin/public` does not exist; no `.dockerignore` exists at repo root. |
| **Dynamic Admin Settings** | `widget_allowed_origins` (`SystemSetting("widget_security")`) and `retention_policy` are persisted in `/admin/settings` (`admin.py:714-731`), but `main.py` CORS and `chat.py`/`leads.py`/`feedback.py`/`retention.py` never read them. `embeddings.py:98` and `providers.py:21` ignore DB `SystemSetting("ai_provider")`. |
| **Admin RBAC UI & Pages** | `faqs/page.tsx` exposes create/edit/delete to `support_agent` (`403` on backend); `knowledge/page.tsx` exposes upload/reindex/toggle/delete to `manager` (`403` on backend); `AdminShell.tsx` lacks route-level RBAC guards; no Audit Log viewer exists despite `GET /admin/audit-logs`; `leads`/`conversations` lack pagination UI. |
| **Widget Interactive State** | `WidgetApp.tsx:77` ignores post-mount `data-open`/`data-lang` updates (breaking `#openDemoWidget` button on `apps/demo/index.html`); Retry fails after session init failure and duplicates user messages on message retry; `LeadConsentForm` `interestedService` options mismatch consultant free-text strings. |
| **pgvector / FTS Retrieval** | `apps/api/app/rag/pipeline.py:277-379` loads all active `KnowledgeChunk` rows into Python RAM rather than using pgvector `<=>` or Postgres `TSVECTOR` SQL queries when connected to PostgreSQL, and re-embeds matching FAQs synchronously per request. |
| **SSE Streaming** | `apps/api/app/api/v1/chat.py:114-142` runs `process_chat_message()` to completion before chunking completed words (simulated streaming rather than upstream token streaming). |
| **Consultant NLP & Substrings** | `apps/api/app/ai/consultant.py:144,190` matches `"ai"` and `"sap"` without word boundaries (`"email"`, `"retail"`, `"whatsapp"` false positives); `intent.py:105` traps service/company questions inside active consultation; `language.py:219` checks concept terms without boundaries; `providers.py:262,267` embeds raw English inside `mr`/`hi` `local_grounded` replies. |

---

## 4. Missing Features & Tooling Gaps

1. **No CI/CD Pipeline:** Zero `.github/workflows/`, PR templates, or issue templates exist.
2. **No ESLint Config:** `apps/admin` `"lint"` runs `tsc --noEmit` only; no ESLint/React lint rules exist, and `apps/admin` uses `any` extensively instead of importing `@godase-ai/shared-types`.
3. **No Visual Screenshots in Repo:** `docs/screenshots/{widget,admin,architecture,database}` does not exist; `README.md` has no visual showcase, Mermaid diagrams, or complete TOC.
4. **No Automated Retention Scheduler / Audit Viewer UI:** `POST /admin/retention/purge` is manual-only, and `/admin/audit-logs` lacks an Admin Dashboard page.
5. **No Admin Frontend Component Tests:** `apps/admin` has zero automated component/unit tests (covered only via Playwright E2E).

---

## 5. Code Quality, Error Handling & DB Schema Concerns

- **Unhandled HTTP 500 Risks in `admin.py`:** `update_lead` and `update_handoff` pass `uuid.UUID` values inside `details` to `log_audit_event()` -> `TypeError` in JSON serialization. Passing `null` in `PATCH` bodies (`exclude_none` missing) or non-existent FK IDs (`assigned_to_id`, `message_id`, `lead_id`) or oversized `Origin` headers (>255 chars) or invalid `verification_status` or corrupt PDF/DOCX uploads can trigger unhandled 500s.
- **Knowledge Toggle Bug (`admin.py:541`):** `toggle_knowledge_document` sets `status = "indexed"` even if the document was `"failed"` with zero chunks.
- **ORM vs. Migration Drift:** `apps/api/alembic/versions/0001_initial_schema.py` omits 28 indexes declared in `apps/api/app/models/entities.py` and duplicates `admin_users.email` unique indexing.
- **Performance:** `list_conversations` performs `2 + 2N` queries (N+1); `get_analytics_breakdown` loads full tables and runs $O(N^2)$ list slicing without ordering; `export_leads_csv` buffers the entire table in memory.

---

## 6. Security Concerns

| Severity | Finding |
| :--- | :--- |
| **High** | **SSRF Redirect & Webhook Bypass:** `extractor.py:95` sets `follow_redirects=True` after checking only the initial URL (3xx redirect to `169.254.169.254`/`127.0.0.1` bypasses check), and `services/handoff.py:35` calls `handoff_webhook_url` without SSRF validation. |
| **High** | **Rate Limiting & Proxy IP Gaps:** Login (`/admin/auth/login`), `/chat/sessions`, `/handoff`, and `/feedback` have no rate limit; chat rate limit keys on `session_id` (bypassed via new sessions); `uvicorn` runs without `--proxy-headers`, collapsing Nginx client IPs; IPv6 masking slices raw string prefixes (`security.py:166`). |
| **Medium** | **In-Memory Token Revocation:** `REVOKED_TOKENS` (`security.py:90`) resets on process restart and is unshared across multi-worker deployments. |
| **Medium** | **CSV Formula Injection & Error Leakage:** `export_leads_csv` outputs unescaped cells (`=`, `+`, `-`, `@`); `add_website_document` returns raw `str(exc)` on exception; `upload_document` reads entire payload before size/magic-byte check. |
| **Medium** | **Production Secret Guard:** Default dev `SECRET_KEY` and `BOOTSTRAP_ADMIN_PASSWORD` in `config.py` are not rejected when `APP_ENV=production`. `WIDGET_ALLOWED_ORIGINS` (`X-Widget-Origin`) is unverified in middleware/deps. |
| **Medium** | **Unauthenticated Session IDOR Surface:** Public session endpoints accept raw `session_id` without a signed visitor token (`SESSION_TOKEN_SECRET` exists in config/env but is unused). |

---

## 7. Prioritized Recommendations

### P0 — Critical Runtime, Docker & Security Fixes (Implement in This Branch)
1. Fix `parents[4]` Docker `IndexError` in `config.py` & `seed.py`, fix `admin.Dockerfile` (`public/` optional/created), add `.dockerignore`, and fix Nginx `add_header` inheritance + `--proxy-headers`.
2. Fix `admin.py` HTTP 500 bugs (`UUID` JSON serialization in audit logs, `exclude_none=True`, FK/constraint/upload exception guards, `toggle_knowledge_document` `"failed"` preservation, CSV formula sanitization, error sanitization).
3. Fix SSRF redirect validation (`follow_redirects=False` + hop-by-hop re-validation & byte limits) and apply SSRF validation to `handoff_webhook_url`.
4. Add rate limiting on `/admin/auth/login`, `/chat/sessions`, `/handoff`, `/feedback` and IP-level fallback on chat, fix IPv6 masking, and add DB/Redis-backed token revocation + startup guard for production secrets.

### P1 — Functional, AI & UI Fixes (Implement in This Branch)
1. Fix `WidgetApp.tsx` (`data-open`/`data-lang` sync, `initSession` retry, duplicate message on retry, `AbortController` + reset cleanup, `config/widget` mount sync, `prototype_disclaimer` & `company`), `LeadConsentForm.tsx` service dropdown mapping + `reviewed` persistence + WCAG label/contrast fixes, and `apps/demo/index.html` local/Nginx links.
2. Fix `AdminShell.tsx` route guards + RBAC button hiding in `faqs/page.tsx` and `knowledge/page.tsx`, consistent `try/catch` error banners, Leads/Conversations pagination & search, Knowledge separate website form fields & confirmation prompts, Analytics timeframe switcher, Settings DB retention/provider diagnostics sync + retention inputs, and add `/audit-logs` viewer page.
3. Fix `consultant.py` / `language.py` / `intent.py` word-boundary bugs, `providers.py` strict EN/MR/HI `local_grounded` output without leaking English notes, `embeddings.py` DB `ai_provider` lookup, `analytics.py` SQL aggregation, `admin.py` N+1 fix, `rag/pipeline.py` Postgres pgvector SQL / FAQ batch embedding efficiency, and Alembic `0002` index/revocation parity migration.

### P2 — Repository Quality, Docs, Screenshots & CI/CD (Implement in This Branch)
1. Add GitHub Actions CI (`ci.yml`), PR/Issue templates, and `CONTRIBUTING.md`.
2. Capture authentic Widget and Admin screenshots into `docs/screenshots/`, fix all schema/doc drift (`DATABASE.md`, `ARCHITECTURE.md`, `INTEGRATION.md`, `API.md`, `SECURITY.md`, `SECURITY_REVIEW.md`, `TESTING_REPORT.md`, `DEPLOYMENT.md`, `IMPROVEMENT_SUMMARY.md`), and redesign root `README.md`.
