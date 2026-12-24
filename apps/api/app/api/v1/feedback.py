from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import verify_widget_origin
from app.core.database import get_db
from app.core.rate_limiter import rate_limiter
from app.core.security import extract_client_ip, mask_ip
from app.models.entities import ChatFeedback, ChatMessage, ChatSession
from app.schemas.chat import FeedbackCreateRequest
from app.services.retention import get_effective_retention_days

router = APIRouter(prefix="/feedback", tags=["feedback"], dependencies=[Depends(verify_widget_origin)])


@router.post("", status_code=status.HTTP_201_CREATED)
def submit_feedback(
    payload: FeedbackCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    client_ip = mask_ip(extract_client_ip(request))
    allowed, _ = rate_limiter.is_allowed(f"feedback:{client_ip}", limit=60, window_seconds=60)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many feedback submissions. Please try again shortly.",
        )

    session = db.get(ChatSession, payload.session_id)
    if not session or session.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found.")

    if payload.message_id is not None:
        msg = db.get(ChatMessage, payload.message_id)
        if not msg or msg.session_id != session.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Referenced message not found in this session.",
            )

    analytics_days, _ = get_effective_retention_days(db)
    fb = ChatFeedback(
        session_id=session.id,
        message_id=payload.message_id,
        rating=payload.rating,
        comment=payload.comment,
        retention_expires_at=datetime.now(timezone.utc) + timedelta(days=analytics_days),
    )
    db.add(fb)
    db.commit()
    return {"id": str(fb.id), "status": "recorded"}
