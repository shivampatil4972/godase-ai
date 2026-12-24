"""Index parity migration aligning DB schema indexes with SQLAlchemy models."""

from alembic import op

revision = "0002_index_parity"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None

INDEXES = [
    ("ix_chat_sessions_is_demo", "chat_sessions", ["is_demo"]),
    ("ix_chat_sessions_retention_expires_at", "chat_sessions", ["retention_expires_at"]),
    ("ix_chat_messages_intent", "chat_messages", ["intent"]),
    ("ix_chat_messages_request_id", "chat_messages", ["request_id"]),
    ("ix_leads_session_id", "leads", ["session_id"]),
    ("ix_leads_interested_service", "leads", ["interested_service"]),
    ("ix_leads_priority", "leads", ["priority"]),
    ("ix_leads_status", "leads", ["status"]),
    ("ix_leads_is_demo", "leads", ["is_demo"]),
    ("ix_leads_retention_expires_at", "leads", ["retention_expires_at"]),
    ("ix_leads_created_at", "leads", ["created_at"]),
    ("ix_knowledge_documents_category", "knowledge_documents", ["category"]),
    ("ix_knowledge_documents_verification_status", "knowledge_documents", ["verification_status"]),
    ("ix_knowledge_documents_status", "knowledge_documents", ["status"]),
    ("ix_knowledge_documents_is_active", "knowledge_documents", ["is_active"]),
    ("ix_knowledge_documents_content_hash", "knowledge_documents", ["content_hash"]),
    ("ix_knowledge_chunks_content_hash", "knowledge_chunks", ["content_hash"]),
    ("ix_faqs_language", "faqs", ["language"]),
    ("ix_faqs_is_published", "faqs", ["is_published"]),
    ("ix_handoff_requests_session_id", "handoff_requests", ["session_id"]),
    ("ix_handoff_requests_status", "handoff_requests", ["status"]),
    ("ix_handoff_requests_is_demo", "handoff_requests", ["is_demo"]),
    ("ix_handoff_requests_created_at", "handoff_requests", ["created_at"]),
    ("ix_chat_feedback_session_id", "chat_feedback", ["session_id"]),
    ("ix_chat_feedback_retention_expires_at", "chat_feedback", ["retention_expires_at"]),
    ("ix_audit_logs_action", "audit_logs", ["action"]),
    ("ix_audit_logs_created_at", "audit_logs", ["created_at"]),
]


def upgrade() -> None:
    for idx_name, table_name, cols in INDEXES:
        op.create_index(idx_name, table_name, cols, unique=False, if_not_exists=True)
    with op.batch_alter_table("knowledge_documents") as batch_op:
        batch_op.drop_constraint("ck_knowledge_documents_verification", type_="check")
        batch_op.create_check_constraint(
            "ck_knowledge_documents_verification",
            "verification_status IN ('verified', 'confirmation_required', 'company_submitted', 'draft')",
        )


def downgrade() -> None:
    with op.batch_alter_table("knowledge_documents") as batch_op:
        batch_op.drop_constraint("ck_knowledge_documents_verification", type_="check")
        batch_op.create_check_constraint(
            "ck_knowledge_documents_verification",
            "verification_status IN ('verified', 'confirmation_required', 'draft')",
        )
    for idx_name, table_name, _cols in reversed(INDEXES):
        op.drop_index(idx_name, table_name=table_name, if_exists=True)
