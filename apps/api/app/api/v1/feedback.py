from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.entities import ChatFeedback, ChatSession
from app.schemas.chat import FeedbackCreateRequest

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("", status_code=status.HTTP_201_CREATED)
def submit_feedback(payload: FeedbackCreateRequest, db: Session = Depends(get_db)):
    session = db.get(ChatSession, payload.session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found.")

    settings = get_settings()
    fb = ChatFeedback(
        session_id=session.id,
        message_id=payload.message_id,
        rating=payload.rating,
        comment=payload.comment,
        retention_expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.retention_days_analytics),
    )
    db.add(fb)
    db.commit()
    return {"id": str(fb.id), "status": "recorded"}
