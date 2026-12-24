from datetime import datetime, timezone
import uuid

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import AuditLog, ChatFeedback, ChatSession, Lead, SystemSetting


def get_effective_retention_days(db: Session) -> tuple[int, int]:
    """Returns (analytics_days, leads_chats_days) honoring Admin SystemSettings overrides."""
    settings = get_settings()
    row = db.get(SystemSetting, "retention_policy")
    if row and isinstance(row.value, dict):
        analytics_days = int(row.value.get("retention_days_analytics", settings.retention_days_analytics))
        leads_days = int(row.value.get("retention_days_leads_chats", settings.retention_days_leads_chats))
        return max(1, analytics_days), max(1, leads_days)
    return settings.retention_days_analytics, settings.retention_days_leads_chats


def run_retention_purge(
    db: Session,
    *,
    actor_id: uuid.UUID | None = None,
    actor_email: str = "system",
    actor_role: str = "system",
) -> dict[str, int]:
    now = datetime.now(timezone.utc)

    expired_feedback = db.execute(
        delete(ChatFeedback).where(
            ChatFeedback.retention_expires_at.is_not(None),
            ChatFeedback.retention_expires_at <= now,
        )
    ).rowcount or 0

    expired_leads = db.execute(
        delete(Lead).where(
            Lead.retention_expires_at.is_not(None),
            Lead.retention_expires_at <= now,
        )
    ).rowcount or 0

    expired_sessions = db.execute(
        delete(ChatSession).where(
            ChatSession.retention_expires_at.is_not(None),
            ChatSession.retention_expires_at <= now,
        )
    ).rowcount or 0

    counts = {
        "feedback_deleted": int(expired_feedback),
        "leads_deleted": int(expired_leads),
        "sessions_deleted": int(expired_sessions),
    }

    db.add(
        AuditLog(
            actor_id=actor_id,
            actor_email=actor_email,
            actor_role=actor_role,
            action="retention_purge_executed",
            resource_type="system",
            resource_id="retention",
            details=counts,
            ip_masked="internal",
        )
    )
    db.commit()
    return counts
