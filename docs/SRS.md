# GODASE AI — Software Requirements Specification (SRS)

**Version:** 1.0.0  
**Date:** 2026-12-20  
**Client Organization:** Godase Consultancy Services (GCS)  
**Project Status:** Prototype Implementation

---

## 1. Purpose & Scope
GODASE AI is an intelligent multilingual business assistant and enquiry qualification system engineered for Godase Consultancy Services (GCS). It bridges website engagement, verified company knowledge retrieval, conversational project requirement discovery, structured project brief generation, consent-first lead persistence, human escalation, and administrative governance.

---

## 2. Functional Requirements

### FR-1: Embeddable Customer Chat Widget
- **FR-1.1:** Floating bottom-right launcher button styled with GCS brand identity (`#00798C` Teal, `#FCC53D` Gold, `#141413` Ink, `Manrope`/`Inter` + Devanagari support).
- **FR-1.2:** Isolated inside Shadow DOM as a reusable Web Component (`widget.js`) so host site CSS cannot distort widget styles.
- **FR-1.3:** Supports welcome messages and suggested starter questions fetched dynamically from `/api/v1/config/widget`.
- **FR-1.4:** Provides streaming AI responses (SSE), timestamps, typing indicator, language selector (`EN`, `मराठी`, `हिंदी`), conversation reset, minimize/maximize, retry on failure, and message feedback (thumbs up/down).
- **FR-1.5:** Accessible via keyboard navigation and responsive on desktop and mobile viewports.

### FR-2: Multilingual AI Conversation Engine
- **FR-2.1:** Supports English, Marathi, Hindi, mixed code-switched conversations, and transliterated Marathi/Hindi (e.g., `"mala website banvaychi ahe"`).
- **FR-2.2:** Automatically detects user language per message while respecting explicit language selection.
- **FR-2.3:** Cross-lingually retrieves English verified knowledge documents when responding to Marathi/Hindi queries.
- **FR-2.4:** Maintains strict session isolation—messages from Session A never leak into Session B.
- **FR-2.5:** Classifies 9 intents: `company_information`, `service_inquiry`, `solution_discovery`, `project_consultation`, `pricing_inquiry`, `lead_generation`, `human_support`, `general_query`, `out_of_scope`.

### FR-3: RAG Knowledge Pipeline
- **FR-3.1:** Ingests verified Markdown, PDF, DOCX, and validated public web sources with file type/size validation (max 10 MB) and SHA-256 deduplication.
- **FR-3.2:** Performs hybrid vector + keyword retrieval with Reciprocal Rank Fusion (RRF), reranking, and metadata filtering (`is_active == true`, `status == indexed`, `verification_status != confirmation_required` for authoritative facts).
- **FR-3.3:** Refuses to invent company prices, delivery dates, SLAs, or unverified facts; provides safe abstention and escalation options when confidence is low.

### FR-4: AI Project Consultant & Lead Engine
- **FR-4.1:** Conversational discovery collects business category, overview, current process, pain points, desired solution, features, user count, existing systems, integrations, optional budget, and timeline one step at a time without dumping a large form upfront.
- **FR-4.2:** Generates a reviewable 11-section Structured Project Brief (`title`, `business_overview`, `problem_statement`, `proposed_solution`, `functional_requirements`, `technical_considerations`, `integrations`, `expected_users`, `pending_questions`, `confirmation_required_items`, `recommended_next_action`).
- **FR-4.3:** Explains why personal details are requested (DPDP Act 2023 aligned) and persists leads to PostgreSQL only with explicit `consent_given = true`.
- **FR-4.4:** Applies transparent priority classification (`HIGH`, `MEDIUM`, `LOW`) and duplicate prevention.

### FR-5: Human Handoff & Admin Dashboard
- **FR-5.1:** Creates persistent `HandoffRequest` records on human request, low confidence, pricing quotation inquiry, complex scope, or confirmation-required queries.
- **FR-5.2:** Never claims a human has already been notified unless an external notification integration confirms delivery.
- **FR-5.3:** Admin dashboard provides RBAC-protected (`super_admin`, `manager`, `support_agent`, `knowledge_manager`) management over Overview KPIs, Leads, Conversations, Documents, FAQs, Handoffs, Analytics, Settings, and Admin Users.

---

## 3. Non-Functional Requirements
- **NFR-1 Security:** Argon2/PBKDF2 password hashing, JWT Bearer auth with configurable expiry, role enforcement on all admin endpoints, CORS allowlisting, prompt-injection sanitization, SQL injection safe ORM queries, masked IPs in audit logs, zero secrets exposed to frontend.
- **NFR-2 Privacy:** Configurable retention policies (default 90 days analytics/feedback logs, 540 days / 18 months enquiries & sessions aligned with GCS Privacy Policy) + data deletion endpoint.
- **NFR-3 Reliability & Observability:** Structured JSON logs with `request_id`, `session_id`, `provider`, `latency_ms`, `retrieval_ms`, `token_usage`, `error_category`.
- **NFR-4 Performance & Portability:** Independently deployable via Docker Compose + Nginx on Linux and local dev environments.
