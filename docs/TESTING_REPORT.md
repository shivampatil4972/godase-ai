# GODASE AI — Verification & Testing Report

**Date:** 2026-12-20  
**Scope:** End-to-end verification across Backend API, RAG Engine, Multilingual AI Conversation Engine, Customer Chat Widget, Admin Dashboard, Demo Integration Site, Security Controls, and 345-Case Evaluation Suite.

---

## 1. Automated Verification Summary

All automated checks listed below ran **after** the final source edits in this repository and exited with status `0`:

| Layer / Check | Command | Outcome | Key Details |
| :--- | :--- | :--- | :--- |
| **Backend Linter** | `apps\api\.venv\Scripts\ruff.exe check apps\api\app` | **PASSED** (`exit 0`) | `All checks passed!` across FastAPI app, RAG, AI, models, schemas, services |
| **Python Unit Tests** | `apps\api\.venv\Scripts\pytest.exe tests\unit ...` | **5/5 PASSED** | Health/readiness, widget config defaults, EN/MR/HI/transliterated language detection, intent classification, hybrid RAG cross-lingual retrieval |
| **Python Integration Tests** | `apps\api\.venv\Scripts\pytest.exe tests\integration ...` | **5/5 PASSED** | Multilingual chat + SSE streaming, conversational project consultant + brief + consent lead persistence, pricing abstention + handoff, DOCX upload/reindex/toggle + FAQ CRUD, demo isolation + data retention purge |
| **Python Security Tests** | `apps\api\.venv\Scripts\pytest.exe tests\security ...` | **5/5 PASSED** | Prompt injection + secret protection, cross-session isolation, RBAC (4 roles) + token revocation on logout, unsafe upload extension + SSRF private/metadata IP blocking, chat rate limiting (HTTP 429) |
| **AI Evaluation Suite** | `tests/evaluations/test_ai_evaluations.py` | **PASSED** (`exit 0`) | **345 manually structured cases** evaluated (`322/345` = **93.33%**, mean latency **27.42 ms**, P95 **36 ms**, **0** prompt-injection unauthorized actions, **0** cross-session leaks; see `docs/EVALUATION.md`) |
| **Live Gemini API Verification** | FastAPI `TestClient` + live `.env` (`AI_PROVIDER=gemini`) | **PASSED** (`exit 0`) | Verified `gemini-3.5-flash-lite` chat + `gemini-embedding-001` (`batchEmbedContents`, 384-dim) across EN, MR, and HI with `x-goog-api-key` headers and redacted logs |
| **Full Python Suite Combined** | `apps\api\.venv\Scripts\pytest.exe tests\unit tests\integration tests\security tests\evaluations -v` | **16/16 PASSED** (`20.86s`) | Combined run executed cleanly in isolated SQLite test/eval DBs (`1` upstream Starlette `BlockingPortal` deprecation warning) |
| **Widget Unit Tests** | `npm.cmd --workspace=@godase-ai/widget run test` | **2/2 PASSED** (`exit 0`) | Vitest Shadow DOM / launcher open / EN-MR-HI welcome switch (`1` test file, `2` tests) |
| **Widget Production Build** | `npm.cmd --workspace=@godase-ai/widget run build` | **PASSED** (`exit 0`) | TypeScript check (`tsc -b`) + Vite IIFE/Web Component bundle `apps/widget/dist/widget.js` (`289.61 kB`, gzip `86.80 kB`) |
| **Admin Production Build** | `npm.cmd --workspace=@godase-ai/admin run build` | **PASSED** (`exit 0`) | Next.js `15.5.31` standalone build, 0 warnings, all 10 App Router routes prerendered (`13/13` static pages) |
| **Browser E2E (Chrome)** | `apps\api\.venv\Scripts\pytest.exe tests\e2e\test_end_to_end_demo.py -v` | **1/1 PASSED** (`27.46s`) | Live FastAPI (`:8000`) + Demo HTML (`:4173`) + Next.js Admin (`:3000`): Shadow DOM launcher, EN/MR/HI switch, Sangola grounded Q&A, Project Consultation -> Structured Brief review -> Consent Lead submission -> Admin login -> Demo toggle -> Lead + Transcript inspection |

---

## 2. Environment Boundaries & Unexecuted Infrastructure Checks

1. **Docker Compose Live Stack (`pgvector` + `Redis` + `Nginx`):**
   - `docker-compose.yml`, `infrastructure/docker/*.Dockerfile`, `infrastructure/docker/init-db.sql`, `apps/api/alembic/versions/0001_initial_schema.py`, and `infrastructure/nginx/nginx.conf` are complete and included in the repository.
   - However, on this Windows host, Docker Desktop's `dockerDesktopLinuxEngine` named pipe and `%USERPROFILE%\.docker\config.json` were unavailable/blocked in the non-interactive execution environment, so **live multi-container `docker compose up` against PostgreSQL 16 + pgvector + Redis was NOT executed here**.
   - Local tests ran against the SQLAlchemy dialect-portable fallback (`sqlite:///.../test_suite.db`, `eval_suite.db`, `e2e_suite.db`). PostgreSQL-specific HNSW/GIN Alembic migrations must be executed with `alembic upgrade head` on a live Docker / PostgreSQL+pgvector host during deployment verification.
2. **External LLM Providers (`Gemini` / `OpenAI`):**
   - Local `.env` (gitignored) was later configured with a user-supplied `GEMINI_API_KEY` (`AI_PROVIDER=gemini`, `gemini-3.5-flash-lite`, `gemini-embedding-001`) and verified live across English, Marathi, and Hindi queries plus 384-dim batch embeddings. Automated offline unit/integration/security/evaluation suites explicitly force `AI_PROVIDER=local_grounded` for deterministic CI execution. `OPENAI_API_KEY` was not configured.
3. **Human Handoff Outbound Webhook:**
   - `HANDOFF_WEBHOOK_URL` remained unset, so Handoff persistence in PostgreSQL/SQLite was verified with `notification_dispatched: false` (no fake human-notified claim).
