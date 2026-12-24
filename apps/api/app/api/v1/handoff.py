from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import verify_widget_origin
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limiter import rate_limiter
from app.core.security import extract_client_ip, mask_ip
from app.schemas.handoff import HandoffCreateRequest, HandoffResponse
from app.services.handoff import create_handoff_request

router = APIRouter(prefix="/handoff", tags=["handoff"], dependencies=[Depends(verify_widget_origin)])


@router.post("", response_model=HandoffResponse, status_code=status.HTTP_201_CREATED)
def create_handoff(
    payload: HandoffCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    settings = get_settings()
    client_ip = mask_ip(extract_client_ip(request))
    allowed, _ = rate_limiter.is_allowed(
        f"handoff:{client_ip}",
        limit=settings.rate_limit_lead_per_minute,
        window_seconds=60,
    )
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many escalation requests from this client. Please try again shortly.",
        )

    try:
        handoff = create_handoff_request(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return HandoffResponse.model_validate(handoff)
