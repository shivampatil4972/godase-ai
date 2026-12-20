from datetime import datetime
from typing import Any, Literal
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


LeadPriority = Literal["high", "medium", "low"]
LeadStatus = Literal[
    "new",
    "contacted",
    "qualified",
    "in_discussion",
    "converted",
    "closed",
    "not_interested",
]


class LeadCreateRequest(BaseModel):
    session_id: uuid.UUID | None = None
    full_name: str = Field(min_length=2, max_length=150)
    phone: str = Field(min_length=7, max_length=32)
    email: EmailStr
    business_category: str = Field(min_length=2, max_length=150)
    interested_service: str = Field(min_length=2, max_length=150)
    project_description: str = Field(min_length=5, max_length=4000)
    project_brief: dict[str, Any] | None = None
    budget_range: str | None = Field(default=None, max_length=120)
    timeline: str | None = Field(default=None, max_length=120)
    consent_given: bool
    consent_text: str | None = Field(default=None, max_length=500)
    lead_source: str = Field(default="widget", max_length=64)
    is_demo: bool = False

    @field_validator("consent_given")
    @classmethod
    def require_consent(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Explicit customer consent is required before submitting an enquiry.")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        digits = "".join(ch for ch in v if ch.isdigit())
        if len(digits) < 7 or len(digits) > 15:
            raise ValueError("Phone number must contain between 7 and 15 digits.")
        return v.strip()


class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID | None
    full_name: str
    phone: str
    email: str
    business_category: str
    interested_service: str
    project_description: str
    project_brief: dict[str, Any] | None
    budget_range: str | None
    timeline: str | None
    consent_given: bool
    consent_timestamp: datetime
    priority: str
    priority_reason: str
    status: str
    lead_source: str
    is_demo: bool
    assigned_to_id: uuid.UUID | None
    internal_notes: str | None
    created_at: datetime
    updated_at: datetime


class LeadUpdateRequest(BaseModel):
    status: LeadStatus | None = None
    priority: LeadPriority | None = None
    assigned_to_id: uuid.UUID | None = None
    internal_notes: str | None = Field(default=None, max_length=4000)
