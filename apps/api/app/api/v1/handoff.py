from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.handoff import HandoffCreateRequest, HandoffResponse
from app.services.handoff import create_handoff_request

router = APIRouter(prefix="/handoff", tags=["handoff"])


@router.post("", response_model=HandoffResponse, status_code=status.HTTP_201_CREATED)
def create_handoff(payload: HandoffCreateRequest, db: Session = Depends(get_db)):
    try:
        handoff = create_handoff_request(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return HandoffResponse.model_validate(handoff)
