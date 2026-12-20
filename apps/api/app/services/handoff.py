import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import ChatMessage, ChatSession, HandoffRequest
from app.schemas.handoff import HandoffCreateRequest


def _generate_handoff_summary(db: Session, session: ChatSession) -> str:
    if session.conversation_summary:
        return session.conversation_summary
    msgs = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
    ).all()
    if not msgs:
        return "Visitor requested human support before exchanging messages."
    parts = [f"{m.role.upper()}: {m.content[:140]}" for m in msgs[-6:]]
    return "\n".join(parts)


def create_handoff_request(db: Session, payload: HandoffCreateRequest) -> HandoffRequest:
    session = db.get(ChatSession, payload.session_id)
    if not session:
        raise ValueError("Chat session not found for handoff request.")

    summary = _generate_handoff_summary(db, session)
    dispatched = False

    settings = get_settings()
    if settings.handoff_webhook_url.strip():
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.post(
                    settings.handoff_webhook_url.strip(),
                    json={
                        "session_id": str(session.id),
                        "trigger_type": payload.trigger_type,
                        "reason": payload.reason,
                        "summary": summary,
                    },
                )
                dispatched = 200 <= resp.status_code < 300
        except Exception:
            dispatched = False

    handoff = HandoffRequest(
        session_id=session.id,
        lead_id=payload.lead_id,
        trigger_type=payload.trigger_type,
        reason=payload.reason.strip(),
        conversation_summary=summary,
        customer_contact=payload.customer_contact,
        status="pending",
        notification_dispatched=dispatched,
        is_demo=payload.is_demo or session.is_demo,
    )
    db.add(handoff)
    db.commit()
    db.refresh(handoff)
    return handoff
