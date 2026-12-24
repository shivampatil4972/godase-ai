# GODASE AI — Security & Privacy Architecture

## 1. Authentication & Role-Based Access Control (RBAC)
- **Password Hashing:** Argon2 (`argon2-cffi`) across all admin credentials with letter+number password complexity validation on create/update.
- **Session Tokens:** Signed JWT (`HS256`, configurable expiry `ACCESS_TOKEN_EXPIRE_MINUTES=30`) with unique `jti` claims revoked in Redis (with bounded memory fallback) on `/admin/auth/logout`, password changes, role edits, and account deactivation (`revoke_user_tokens`).
- **RBAC Matrix:**
  - `super_admin`: Full access including admin user management (`users:*`, blocking self-demotion/self-deactivation) and data retention purge (`retention:execute`).
  - `manager`: Leads (read/write/export), conversations, handoffs, analytics, settings, FAQs, audit logs.
  - `support_agent`: Leads (read/write — no bulk CSV export), conversations, handoffs, FAQs (read).
  - `knowledge_manager`: Knowledge documents (read/write/reindex/delete), FAQs (read/write), conversations (read), analytics (read).

## 2. Prompt Injection & Untrusted Content Controls
- User messages and ingested knowledge documents are scanned (`detect_prompt_injection`) before retrieval/generation; detections in uploaded sources are audit-logged (`logging`).
- System prompts explicitly instruct models to treat retrieved chunks and user text as untrusted data.
- Security boundaries are enforced in Python backend code—never solely by system prompts:
  - AI never directly mutates DB tables, bypasses consent checks, or sends outbound notifications without backend validation.
  - Output text is sanitized (`sanitize_output_text`) to strip executable HTML/script/`<iframe>`/`<svg>`/`javascript:` fragments.

## 3. Infrastructure & Input Hardening
- **CORS & Widget Origin Allowlisting:** Explicit CORS origin allowlist (`CORS_ALLOWED_ORIGINS`) plus `verify_widget_origin` against the persisted Admin `widget_allowed_origins` setting (`localhost`/`127.0.0.1` loopback origins honored for local demo).
- **Rate Limiting:** Redis-backed (with 30s retry backoff + bounded memory fallback) limits across `/admin/auth/login` (15/min), `/chat/messages` + `/feedback`, and `/chat/sessions`, `/reset`, `/leads`, `/handoff`.
- **File Upload & SSRF Protection:** Streaming size caps enforce `MAX_UPLOAD_SIZE_MB`; validator verifies PDF (`%PDF-`) / DOCX ZIP magic headers, bounds PDF pages (`<=300`) and uncompressed XML (`<=50 MB`), and rejects binary payloads in `.md`/`.txt`. Website ingestion uses `follow_redirects=False`, validates every hop via `validate_safe_external_url` (blocking loopback, RFC1918, link-local metadata, Docker internal hostnames `postgres`/`redis`/`api`/`admin`, `.local`, `.internal`), and caps response streams at 2 MB.
- **CSV Formula Neutralization:** `sanitize_csv_cell` escapes leading `=`, `+`, `-`, `@`, tab, or CR characters in exported lead CSVs.
- **Production Boot Guard:** Starting with `APP_ENV=production` rejects placeholder `SECRET_KEY`/`SESSION_TOKEN_SECRET`/`BOOTSTRAP_ADMIN_PASSWORD` values.
- **Zero Secrets in Frontend:** LLM API keys (`GEMINI_API_KEY`, `OPENAI_API_KEY`), DB credentials, and JWT secrets remain exclusively server-side.

## 4. Privacy & DPDP Act 2023 Alignment
- **Explicit Consent Enforcement:** `POST /api/v1/leads` requires `consent_given = true` at both Pydantic schema and PostgreSQL `CHECK` constraint levels.
- **IP Masking:** IPv4 addresses are masked to `/24` (`x.y.z.0`) and IPv6 addresses to `/48` (`hextet:hextet:hextet::`) in audit logs and rate-limiter keys.
- **Configurable Retention:** Retention policy honors Admin DB `retention_policy` overrides (default 540 days leads/chats, 90 days analytics/feedback).
- **Session Isolation:** Each visitor chat session is scoped to its own UUID; cross-session history is never shared across sessions.
