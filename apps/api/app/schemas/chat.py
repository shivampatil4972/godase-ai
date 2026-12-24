from datetime import datetime
from typing import Any, Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field


SupportedLang = Literal["en", "mr", "hi"]


class SessionCreateRequest(BaseModel):
    visitor_id: str | None = Field(default=None, max_length=120)
    preferred_language: SupportedLang = "en"
    origin: str | None = Field(default=None, max_length=255)
    is_demo: bool = False


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    visitor_id: str
    language: SupportedLang
    preferred_language: SupportedLang
    is_demo: bool
    created_at: datetime


class ChatMessageCreateRequest(BaseModel):
    session_id: uuid.UUID
    content: str = Field(min_length=1, max_length=4000)
    language: SupportedLang | None = None
    stream: bool = False


class SourceReferenceSchema(BaseModel):
    document_id: str
    title: str
    source_url: str
    category: str
    verification_status: str
    score: float | None = None


class ProjectBriefSchema(BaseModel):
    project_title: str
    customer_business_overview: str
    problem_statement: str
    proposed_solution: str
    functional_requirements: list[str]
    technical_considerations: list[str]
    integrations: list[str]
    expected_users: str
    budget_range: str | None = None
    pending_questions: list[str]
    confirmation_required_items: list[str]
    recommended_next_action: str


class ConsultationProgressSchema(BaseModel):
    active: bool = False
    collected_fields: dict[str, str] = Field(default_factory=dict)
    missing_fields: list[str] = Field(default_factory=list)
    ready_for_brief: bool = False
    brief: ProjectBriefSchema | None = None
    brief_reviewed: bool = False


class ChatMessageDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID
    role: str
    content: str
    detected_language: str | None = None
    intent: str | None = None
    confidence_score: float | None = None
    sources: list[dict[str, Any]] = Field(default_factory=list)
    provider_used: str | None = None
    latency_ms: int = 0
    created_at: datetime


class ChatResponseDTO(BaseModel):
    request_id: str
    session_id: uuid.UUID
    message: ChatMessageDTO
    suggested_actions: list[str] = Field(default_factory=list)
    consultation: ConsultationProgressSchema | None = None
    handoff_recommended: bool = False
    handoff_reason: str | None = None
    request_lead_consent: bool = False


class FeedbackCreateRequest(BaseModel):
    session_id: uuid.UUID
    message_id: uuid.UUID | None = None
    rating: Literal["up", "down"]
    comment: str | None = Field(default=None, max_length=1000)


class WidgetConfigResponse(BaseModel):
    chatbot_name: str
    tagline: str
    brand_colors: dict[str, str]
    welcome_messages: dict[str, str]
    suggested_questions: dict[str, list[str]]
    supported_languages: list[str]
    prototype_disclaimer: str
