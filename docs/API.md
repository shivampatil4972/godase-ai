# GODASE AI — API Reference

**Base Path:** `/api/v1`  
**OpenAPI Interactive Swagger UI:** `/api/v1/docs`  
**OpenAPI JSON Schema:** `/api/v1/openapi.json`

---

## 1. Health & Configuration Endpoints

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Public | Liveness check (`{"status": "ok"}`) |
| `GET` | `/api/v1/ready` | Public | Readiness check returning DB dialect, `pgvector` status, Redis connection, and AI provider diagnostics |
| `GET` | `/api/v1/config/widget` | Public | Dynamic widget config (chatbot name, tagline, brand colors, EN/MR/HI welcome messages, suggested starter questions) |

---

## 2. Customer Chat & Engagement Endpoints

| Method | Endpoint | Rate Limit / Origin | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/chat/sessions` | `RATE_LIMIT_LEAD_PER_MINUTE` + Allowed Origin | Create isolated chat session (`preferred_language`, `origin`, `is_demo`) |
| `GET` | `/api/v1/chat/sessions/{id}/messages` | — | Fetch messages strictly for `session_id` |
| `POST` | `/api/v1/chat/sessions/{id}/reset` | `RATE_LIMIT_LEAD_PER_MINUTE` + Allowed Origin | Reset/start fresh session preserving language preference |
| `POST` | `/api/v1/chat/messages` | `RATE_LIMIT_CHAT_PER_MINUTE` + Allowed Origin | Process message through language detect, intent, RAG, consultant, and safety checks; supports `stream: true` SSE |
| `POST` | `/api/v1/leads` | `RATE_LIMIT_LEAD_PER_MINUTE` + Allowed Origin | Persist consent-verified lead (`consent_given: true` required), deduplicate 24h normalized-phone/email window, apply HIGH/MEDIUM/LOW rules |
| `POST` | `/api/v1/handoff` | `RATE_LIMIT_LEAD_PER_MINUTE` + Allowed Origin | Create `HandoffRequest` (validates optional `lead_id`, SSRF-checked webhook if configured) & honest `notification_dispatched` status |
| `POST` | `/api/v1/feedback` | `RATE_LIMIT_CHAT_PER_MINUTE` + Allowed Origin | Record `up` / `down` message helpfulness feedback |

---

## 3. Administrative Endpoints (JWT Bearer + RBAC)

| Method | Endpoint | Required Permission | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/admin/auth/login` | Public (`15/min` per IP) | Authenticate admin user, return JWT Bearer token |
| `POST` | `/api/v1/admin/auth/logout` | Authenticated | Revoke JWT `jti` (stored in Redis or memory blacklist) and record audit log |
| `GET` | `/api/v1/admin/auth/me` | Authenticated | Return active user profile and role |
| `GET` | `/api/v1/admin/dashboard` | `dashboard:read` | Real DB-backed KPI overview (`?include_demo=false\|true`) |
| `GET` | `/api/v1/admin/leads` | `leads:read` | Search, filter (`status`, `priority`, `include_demo`), paginate leads |
| `GET` | `/api/v1/admin/leads/{id}` | `leads:read` | Lead detail + structured brief + linked conversation history |
| `PATCH` | `/api/v1/admin/leads/{id}` | `leads:write` | Update lead status, priority, assignee UUID, internal notes |
| `GET` | `/api/v1/admin/leads/export` | `leads:export` | Stream formula-sanitized CSV export (`super_admin` and `manager` only) |
| `GET` | `/api/v1/admin/conversations` | `conversations:read` | Paginated session list (`page`, `page_size`) with language, summary, and handoff status |
| `GET` | `/api/v1/admin/conversations/{id}` | `conversations:read` | Full message transcript, intents, confidence, and sources |
| `GET` | `/api/v1/admin/handoffs` | `handoffs:read` | List human escalation queue |
| `PATCH` | `/api/v1/admin/handoffs/{id}` | `handoffs:write` | Update escalation status and resolution notes |
| `GET` | `/api/v1/admin/documents` | `documents:read` | List indexed knowledge documents and versions |
| `POST` | `/api/v1/admin/documents` | `documents:write` | Upload PDF, DOCX, or Markdown (`MAX_UPLOAD_SIZE_MB`) |
| `POST` | `/api/v1/admin/documents/website` | `documents:write` | SSRF-guarded fetch & index of external public URL |
| `POST` | `/api/v1/admin/documents/{id}/reindex` | `documents:write` | Re-chunk, re-embed, and bump document version |
| `PATCH` | `/api/v1/admin/documents/{id}` | `documents:write` | Activate / deactivate document |
| `DELETE` | `/api/v1/admin/documents/{id}` | `documents:write` | Remove document and cascade-delete chunks |
| `GET` | `/api/v1/admin/faqs` | `faqs:read` | List multilingual FAQs |
| `POST/PATCH/DELETE` | `/api/v1/admin/faqs` | `faqs:write` | Create, edit, publish/unpublish, delete FAQs |
| `GET` | `/api/v1/admin/analytics` | `analytics:read` | Daily trends, service interest, languages, unanswered questions, latency |
| `GET/PATCH` | `/api/v1/admin/settings` | `settings:read` / `write` | Update widget copy, suggested questions, AI provider, retention, allowed origins |
| `GET/POST/PATCH` | `/api/v1/admin/users` | `users:read` / `write` | Manage admin users (`super_admin` only) |
| `POST` | `/api/v1/admin/retention/purge` | `retention:execute` | Execute retention purge over expired sessions/leads/feedback (`super_admin` only) |
| `GET` | `/api/v1/admin/audit-logs` | `audit:read` | View administrative audit trail |
