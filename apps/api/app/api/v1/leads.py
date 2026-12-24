from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import verify_widget_origin
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limiter import rate_limiter
from app.core.security import extract_client_ip, mask_ip
from app.schemas.lead import LeadCreateRequest, LeadResponse
from app.services.leads import create_lead_with_consent

router = APIRouter(prefix="/leads", tags=["leads"], dependencies=[Depends(verify_widget_origin)])


@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def submit_lead(
    payload: LeadCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    settings = get_settings()
    client_ip = mask_ip(extract_client_ip(request))
    allowed, _ = rate_limiter.is_allowed(
        f"lead:{client_ip}",
        limit=settings.rate_limit_lead_per_minute,
        window_seconds=60,
    )
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded for lead submission. Please try again shortly.",
        )

    try:
        lead, _is_dup = create_lead_with_consent(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return LeadResponse.model_validate(lead)
