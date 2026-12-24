# GODASE AI — Security Review & Hardening Report

**Audit Scope:** `apps/api`, `apps/widget`, `apps/admin`, `apps/demo`, `infrastructure/`, `.env.example`, Git history & working tree  
**Review Date:** 2026-12-24  
**Branch:** `improve/repository-quality`

---

## 1. Secret & Credential Hygiene Audit

| Check | Result | Verification Notes |
| :--- | :--- | :--- |
| `.gitignore` excludes `.env`, `*.db`, `node_modules`, `.venv`, `dist`, `.next` | **PASS** | Local `.env` (containing user-supplied test credentials) and local SQLite files (`*.db`) remain untracked and unpushed |
| Client bundles (`apps/widget`, `apps/admin`, `apps/demo`) audited for API keys / JWT secrets | **PASS** | No `GEMINI_API_KEY`, `OPENAI_API_KEY`, `SECRET_KEY`, or DB credentials appear in frontend code or `widget.js` |
| `.env.example` contains placeholder templates only | **PASS** | Uses clearly labeled `CHANGE_ME_...` / empty API key placeholders; `APP_ENV=production` rejects placeholder secrets at FastAPI boot (`validate_production_secrets`) |

---

## 2. Vulnerabilities Identified & Remediated in This Branch

| Severity | Finding | Remediation Applied | File(s) Modified |
| :---: | :--- | :--- | :--- |
| **High** | Logout JWT revocation only stored JTI in in-memory set, lost across workers or restarts | Switched `revoke_token` / `is_token_revoked` to Redis (`revoked_jti:*` with TTL) + bounded memory fallback; added `revoke_user_tokens` on admin role change/password reset/deactivation | [security.py](../apps/api/app/core/security.py), [admin.py](../apps/api/app/api/v1/admin.py) |
| **High** | SSRF website ingestion used `follow_redirects=True` (allowing 302 bounce to `127.0.0.1`/RFC1918/metadata) and had no body size bound | Disabled auto-redirects (`follow_redirects=False`), validated each hop with `validate_safe_external_url`, expanded internal Docker service hostnames (`postgres`, `redis`, `api`, `admin`), and capped streams at `2 MB` | [extractor.py](../apps/api/app/rag/extractor.py), [security.py](../apps/api/app/core/security.py) |
| **High** | Production `APP_ENV=production` could start with placeholder secrets and seed demo data by default | Added `validate_production_secrets()` boot check + `SEED_DEMO_RECORDS` defaults `false` when `APP_ENV=production` | [config.py](../apps/api/app/core/config.py), [main.py](../apps/api/app/main.py) |
| **Medium** | `admin/auth/login`, `/chat/sessions`, `/reset`, `/handoff`, and `/feedback` lacked per-IP/session rate limiting | Added `15/min` rate limiting on `POST /admin/auth/login` and enforced fixed-window limits on all public chat/lead/handoff/feedback routes | [admin.py](../apps/api/app/api/v1/admin.py), [chat.py](../apps/api/app/api/v1/chat.py), [handoff.py](../apps/api/app/api/v1/handoff.py), [feedback.py](../apps/api/app/api/v1/feedback.py) |
| **Medium** | Admin CSV lead export allowed formula injection (`=`, `+`, `-`, `@`) and streamed detached SQLAlchemy ORM rows after commit | Added `sanitize_csv_cell` prefixing `'`; serialized row DTOs before audit commit inside `export_leads_csv` | [security.py](../apps/api/app/core/security.py), [admin.py](../apps/api/app/api/v1/admin.py) |
| **Medium** | PDF/DOCX uploads lacked binary magic-header verification and unbounded ZIP decompression checks; upload read entire file into RAM before checking limit | Added `%PDF-` header check, page limit (`300`), DOCX `PK` + uncompressed XML cap (`50 MB`), null-byte rejection for `.md`/`.txt`, and chunked 1 MB streaming size check (`413`) | [extractor.py](../apps/api/app/rag/extractor.py), [admin.py](../apps/api/app/api/v1/admin.py) |
| **Medium** | Widget origin allowlist setting in Admin Dashboard was not enforced on public widget API requests | Added `verify_widget_origin` dependency checking `Origin` / `Referer` against persisted `widget_allowed_origins` (`localhost`/`127.0.0.1` loopback allowed for local preview) | [deps.py](../apps/api/app/api/deps.py), [security.py](../apps/api/app/core/security.py), [chat.py](../apps/api/app/api/v1/chat.py), [leads.py](../apps/api/app/api/v1/leads.py), [handoff.py](../apps/api/app/api/v1/handoff.py), [feedback.py](../apps/api/app/api/v1/feedback.py) |
| **Medium** | Containers ran as UID 0 (`root`) and Nginx `location = /widget.js` dropped inherited server security headers | Added unprivileged `appuser` / `nextjs` users + `--proxy-headers` in Dockerfiles and restored security headers inside `location = /widget.js` | [api.Dockerfile](../infrastructure/docker/api.Dockerfile), [admin.Dockerfile](../infrastructure/docker/admin.Dockerfile), [nginx.conf](../infrastructure/nginx/nginx.conf) |
| **Low** | IPv6 masking returned unmasked string; `sanitize_output_text` only stripped `<script>` tags | Implemented `/48` IPv6 network masking and added `<iframe>`/`<object>`/`<svg>`/`javascript:` output filtering + `log_audit_event` UUID JSON serialization | [security.py](../apps/api/app/core/security.py), [deps.py](../apps/api/app/api/deps.py) |
| **Low** | Super Admin could disable/demote themselves via UI/API; Next.js Admin RBAC navigation & page checks were UI-only | Blocked self-deactivation/self-demotion in backend + hid self-toggle in UI; added route-level RBAC guards + 401 token auto-clear in Admin client | [admin.py](../apps/api/app/api/v1/admin.py), [users/page.tsx](../apps/admin/src/app/users/page.tsx), [AdminShell.tsx](../apps/admin/src/components/AdminShell.tsx), [api.ts](../apps/admin/src/lib/api.ts) |

---

## 3. Verified Security Controls & Automated Tests

All 8 security tests in [test_security_boundaries.py](../tests/security/test_security_boundaries.py) plus the 20 prompt-injection & 10 session-isolation cases in `tests/evaluations/test_ai_evaluations.py` passed cleanly after all edits (`20/20` Pytest pass):
- Prompt-injection override detection (`0/20` unauthorized actions)
- Strict `session_id` isolation (`0/10` cross-session leaks)
- 4-role RBAC enforcement & JWT revocation on logout (`401` after logout)
- Unsafe file upload rejection (`.exe`) + SSRF internal/metadata IP blocking + `follow_redirects=False` redirect SSRF blocking
- Chat message (`429`) and Admin login (`429`) rate limiting
- CSV formula injection neutralization (`'`-prefixed dangerous cells verified via `/api/v1/admin/leads/export`)

---

## 4. Residual Risks & Pre-Production Recommendations

1. **TLS Termination Required:** Terminate HTTPS via Certbot/Cloudflare/Load Balancer before opening to public internet; configure `CORS_ALLOWED_ORIGINS` and Admin `Allowed Widget Origins` to exact production domains (`https://www.godaseconsultancy.com`) instead of `*`.
2. **Nginx Upstream Rate Limiting & CSP Review:** Add Edge/Nginx connection limits (`limit_req_zone`) alongside FastAPI's Redis limiter and verify Admin CSP headers on production host.
3. **PostgreSQL + Redis Live Container Verification:** Confirm Redis token revocation, `pgvector` HNSW indexes, and Alembic migrations inside Docker on a Linux/Docker host before production launch.
