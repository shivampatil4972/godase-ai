from datetime import datetime
from typing import Any, Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field


HandoffStatus = Literal["pending", "assigned", "in_progress", "resolved", "cancelled"]


class HandoffCreateRequest(BaseModel):
    session_id: uuid.UUID
    lead_id: uuid.UUID | None = None
    trigger_type: Literal[
        "customer_request",
        "low_confidence",
        "pricing_quote",
        "complex_project",
        "company_approval",
    ] = "customer_request"
    reason: str = Field(min_length=3, max_length=1000)
    customer_contact: dict[str, Any] | None = None
    is_demo: bool = False


class HandoffUpdateRequest(BaseModel):
    status: HandoffStatus | None = None
    assigned_to_id: uuid.UUID | None = None
    resolution_notes: str | None = Field(default=None, max_length=2000)


class HandoffResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID
    lead_id: uuid.UUID | None
    trigger_type: str
    reason: str
    conversation_summary: str
    customer_contact: dict[str, Any] | None
    status: str
    notification_dispatched: bool
    assigned_to_id: uuid.UUID | None
    resolution_notes: str | None
    is_demo: bool
    created_at: datetime
    updated_at: datetime
