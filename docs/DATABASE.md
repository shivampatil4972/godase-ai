# GODASE AI — Database Architecture & ER Diagram

**Database Engine:** PostgreSQL 16 + `pgvector` extension  
**ORM & Migrations:** SQLAlchemy 2.x + Alembic  
**Primary Keys:** UUIDv4 (`UUID(as_uuid=True)`) across all core tables

---

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    ADMIN_USERS ||--o{ LEADS : "assigned_to"
    ADMIN_USERS ||--o{ KNOWLEDGE_DOCUMENTS : "uploaded_by"
    ADMIN_USERS ||--o{ FAQS : "created_by"
    ADMIN_USERS ||--o{ HANDOFF_REQUESTS : "assigned_to"
    ADMIN_USERS ||--o{ AUDIT_LOGS : "actor"

    CHAT_SESSIONS ||--o{ CHAT_MESSAGES : "contains"
    CHAT_SESSIONS ||--o{ LEADS : "originates"
    CHAT_SESSIONS ||--o{ HANDOFF_REQUESTS : "escalates"
    CHAT_SESSIONS ||--o{ CHAT_FEEDBACK : "receives"

    CHAT_MESSAGES ||--o{ CHAT_FEEDBACK : "rated_by"
    LEADS ||--o{ HANDOFF_REQUESTS : "linked_to"
    KNOWLEDGE_DOCUMENTS ||--o{ KNOWLEDGE_CHUNKS : "split_into"

    ADMIN_USERS {
        uuid id PK
        string email UK
        string full_name
        string password_hash
        string role
        boolean is_active
        datetime last_login_at
        datetime created_at
    }

    CHAT_SESSIONS {
        uuid id PK
        string visitor_id
        string language
        string preferred_language
        string origin
        text conversation_summary
        jsonb consultation_state
        boolean is_demo
        datetime retention_expires_at
        datetime created_at
        datetime updated_at
    }

    CHAT_MESSAGES {
        uuid id PK
        uuid session_id FK
        string role
        text content
        string detected_language
        string intent
        float confidence_score
        jsonb sources
        string provider_used
        int tokens_input
        int tokens_output
        int latency_ms
        string request_id
        datetime created_at
    }

    LEADS {
        uuid id PK
        uuid session_id FK
        string full_name
        string phone
        string email
        string business_category
        string interested_service
        text project_description
        jsonb project_brief
        string budget_range
        string timeline
        boolean consent_given
        datetime consent_timestamp
        string priority
        string priority_reason
        string status
        string lead_source
        string dedup_hash
        boolean is_demo
        uuid assigned_to_id FK
        datetime retention_expires_at
        datetime created_at
    }

    SERVICES {
        uuid id PK
        string slug UK
        string name
        string category
        text summary
        jsonb capabilities
        string source_url
        boolean is_active
    }

    KNOWLEDGE_DOCUMENTS {
        uuid id PK
        string title
        string filename
        string source_type
        string source_url
        string category
        string verification_status
        string status
        boolean is_active
        int version
        string content_hash
        int chunk_count
        uuid uploaded_by_id FK
        datetime last_indexed_at
        datetime created_at
    }

    KNOWLEDGE_CHUNKS {
        uuid id PK
        uuid document_id FK
        int chunk_index
        string heading
        text content
        string content_hash
        int token_count
        jsonb metadata_json
        vector embedding
        tsvector search_tsv
        datetime created_at
    }

    FAQS {
        uuid id PK
        text question
        text answer
        string language
        string category
        boolean is_published
        string source_url
        int display_order
        uuid created_by_id FK
        datetime created_at
    }

    HANDOFF_REQUESTS {
        uuid id PK
        uuid session_id FK
        uuid lead_id FK
        string trigger_type
        text reason
        text conversation_summary
        jsonb customer_contact
        string status
        boolean notification_dispatched
        uuid assigned_to_id FK
        text resolution_notes
        datetime created_at
    }

    CHAT_FEEDBACK {
        uuid id PK
        uuid session_id FK
        uuid message_id FK
        string rating
        text comment
        datetime created_at
    }

    AUDIT_LOGS {
        uuid id PK
        uuid actor_id FK
        string actor_email
        string actor_role
        string action
        string resource_type
        string resource_id
        jsonb details
        string ip_masked
        string request_id
        datetime created_at
    }
```

---

## 2. Indexing, Constraints & Retention
- **Vector Index:** `knowledge_chunks.embedding` (`Vector(384)`) indexed via HNSW cosine similarity (`vector_cosine_ops`) on PostgreSQL.
- **Keyword Hybrid Index:** `knowledge_chunks.search_tsv` indexed via PostgreSQL `GIN` index (`to_tsvector('simple', content)`).
- **Session Isolation:** `chat_messages.session_id` indexed; every query requires the active `session_id` UUID and rejects cross-session enumeration on customer endpoints.
- **Consent Integrity:** `CHECK (consent_given = true)` enforced at API validation and DB level for customer lead persistence (`leads.consent_given`).
- **Retention & Deletion Policy:**
  - `chat_sessions`, `leads`: configurable `RETENTION_DAYS_LEADS` (default 540 days / 18 months per GCS Privacy Policy).
  - `chat_feedback`, `audit_logs` / analytics telemetry: configurable `RETENTION_DAYS_ANALYTICS` (default 90 days).
  - Admin retention purge service deletes/anonymizes expired records and logs purge execution to `audit_logs`.
