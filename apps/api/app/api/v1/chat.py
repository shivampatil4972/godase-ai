from datetime import datetime, timedelta, timezone
import json
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.engine import process_chat_message
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limiter import rate_limiter
from app.core.security import mask_ip
from app.models.entities import ChatMessage, ChatSession
from app.schemas.chat import (
    ChatMessageCreateRequest,
    ChatMessageDTO,
    ChatResponseDTO,
    SessionCreateRequest,
    SessionResponse,
)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/sessions", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def create_chat_session(
    payload: SessionCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    settings = get_settings()
    now = datetime.now(timezone.utc)
    visitor_id = payload.visitor_id or f"vis-{uuid.uuid4().hex[:12]}"
    ua = (request.headers.get("user-agent") or "")[:200]
    session = ChatSession(
        visitor_id=visitor_id,
        language=payload.preferred_language,
        preferred_language=payload.preferred_language,
        origin=payload.origin or request.headers.get("origin"),
        user_agent_summary=ua,
        consultation_state={},
        is_demo=payload.is_demo,
        retention_expires_at=now + timedelta(days=settings.retention_days_leads_chats),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return SessionResponse.model_validate(session)


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageDTO])
def get_session_messages(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    session = db.get(ChatSession, session_id)
    if not session or session.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found.")
    rows = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
    ).all()
    return [ChatMessageDTO.model_validate(r) for r in rows]


@router.post("/sessions/{session_id}/reset")
def reset_chat_session(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    session = db.get(ChatSession, session_id)
    if not session or session.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found.")
    # Create a fresh session preserving visitor preference while keeping audit integrity
    new_session = ChatSession(
        visitor_id=session.visitor_id,
        language=session.preferred_language,
        preferred_language=session.preferred_language,
        origin=session.origin,
        user_agent_summary=session.user_agent_summary,
        consultation_state={},
        is_demo=session.is_demo,
        retention_expires_at=session.retention_expires_at,
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return SessionResponse.model_validate(new_session)


@router.post("/messages", response_model=ChatResponseDTO)
def send_chat_message(
    payload: ChatMessageCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    settings = get_settings()
    client_ip = mask_ip(request.client.host if request.client else None)
    allowed, _remaining = rate_limiter.is_allowed(
        f"chat:{client_ip}:{payload.session_id}",
        limit=settings.rate_limit_chat_per_minute,
        window_seconds=60,
    )
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many messages sent in a short window. Please wait a moment and try again.",
        )

    session = db.get(ChatSession, payload.session_id)
    if not session or session.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found.")

    req_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    result = process_chat_message(
        db,
        session=session,
        user_content=payload.content,
        explicit_language=payload.language,
        request_id=req_id,
    )

    if payload.stream:
        def _sse_generator():
            words = result.message.content.split(" ")
            chunk_buf = []
            for idx, word in enumerate(words):
                chunk_buf.append(word)
                if len(chunk_buf) >= 4 or idx == len(words) - 1:
                    token_text = " ".join(chunk_buf) + ("" if idx == len(words) - 1 else " ")
                    yield f"event: token\ndata: {json.dumps({'text': token_text}, ensure_ascii=False)}\n\n"
                    chunk_buf.clear()
            yield f"event: done\ndata: {result.model_dump_json()}\n\n"

        return StreamingResponse(
            _sse_generator(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    return result
