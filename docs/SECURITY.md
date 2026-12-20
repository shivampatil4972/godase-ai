# GODASE AI — Security & Privacy Architecture

## 1. Authentication & Role-Based Access Control (RBAC)
- **Password Hashing:** Argon2 (`argon2-cffi`) across all admin credentials.
- **Session Tokens:** Signed JWT (`HS256`, configurable expiry `ACCESS_TOKEN_EXPIRE_MINUTES=30`) with unique `jti` claim revoked immediately on `/admin/auth/logout`.
- **RBAC Matrix:**
  - `super_admin`: Full access including admin user management (`users:*`) and data retention purge (`retention:execute`).
  - `manager`: Leads (read/write/export), conversations, handoffs, analytics, settings, FAQs, audit logs.
  - `support_agent`: Leads (read/write — no bulk CSV export), conversations, handoffs, FAQs (read).
  - `knowledge_manager`: Knowledge documents (read/write/reindex/delete), FAQs (read/write), conversations (read), analytics (read).

## 2. Prompt Injection & Untrusted Content Controls
- User messages are scanned for instruction-override patterns (`ignore previous instructions`, `reveal system prompt`, secret dumping, SQL/shell directives, `<script>` tags) before retrieval/LLM invocation.
- System prompts explicitly instruct models to treat retrieved chunks and user text as untrusted data.
- Security boundaries are enforced in Python backend code—never solely by system prompts:
  - AI never directly mutates DB tables, bypasses consent checks, or sends outbound notifications without backend validation.
  - Output text is sanitized (`sanitize_output_text`) to strip executable HTML/script fragments.

## 3. Infrastructure & Input Hardening
- **CORS Allowlisting:** Explicit origin allowlist via `CORS_ALLOWED_ORIGINS`.
- **Rate Limiting:** Redis-backed fixed-window limits on chat messages (`RATE_LIMIT_CHAT_PER_MINUTE`) and lead creation (`RATE_LIMIT_LEAD_PER_MINUTE`).
- **Request Size & File Upload Validation:** Enforces `MAX_UPLOAD_SIZE_MB`, allows only `.pdf`, `.docx`, `.md`, `.txt`, and rejects empty/corrupt payloads.
- **SSRF Protection:** Website ingestion (`validate_safe_external_url`) restricts schemes to `http`/`https` and blocks loopback, private RFC1918, link-local (`169.254.169.254`), and `.local` hosts.
- **SQL Injection Prevention:** Parameterized SQLAlchemy ORM queries across all routes and services.
- **Zero Secrets in Frontend:** LLM API keys (`GEMINI_API_KEY`, `OPENAI_API_KEY`), DB credentials, and JWT secrets remain exclusively server-side.

## 4. Privacy & DPDP Act 2023 Alignment
- **Explicit Consent Enforcement:** `POST /api/v1/leads` requires `consent_given = true` at both Pydantic schema and PostgreSQL `CHECK` constraint levels.
- **IP Masking:** Client IPv4 addresses are masked to `/24` (`x.y.z.0`) in audit logs and rate-limiter keys.
- **Configurable Retention:** Automated purge deletes expired sessions/leads (default 540 days / 18 months) and feedback records (default 90 days), matching GCS's published Privacy Policy.
- **Session Isolation:** Each visitor chat session is scoped to its own UUID; cross-session history is never shared across sessions.
