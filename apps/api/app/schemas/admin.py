from datetime import datetime
import re
from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator


AdminRole = Literal["super_admin", "manager", "support_agent", "knowledge_manager"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AdminLoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=6, max_length=200)

    @field_validator("email")
    @classmethod
    def validate_email_fmt(cls, v: str) -> str:
        val = v.strip().lower()
        if not EMAIL_RE.match(val):
            raise ValueError("Invalid email format.")
        return val


class AdminUserCreateRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8, max_length=200)
    role: AdminRole = "support_agent"

    @field_validator("email")
    @classmethod
    def validate_email_fmt(cls, v: str) -> str:
        val = v.strip().lower()
        if not EMAIL_RE.match(val):
            raise ValueError("Invalid email format.")
        return val

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not re.search(r"[A-Za-z]", v) or not re.search(r"\d", v):
            raise ValueError("Password must include both letters and numbers.")
        return v


class AdminUserUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    role: AdminRole | None = None
    is_active: bool | None = None
    password: str | None = Field(default=None, min_length=8, max_length=200)

    @field_validator("password")
    @classmethod
    def validate_optional_password_strength(cls, v: str | None) -> str | None:
        if v is not None and (not re.search(r"[A-Za-z]", v) or not re.search(r"\d", v)):
            raise ValueError("Password must include both letters and numbers.")
        return v


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str
    role: str
    is_active: bool
    last_login_at: datetime | None
    created_at: datetime


class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: AdminUserResponse


class SettingsUpdateRequest(BaseModel):
    chatbot_name: str | None = Field(default=None, max_length=80)
    tagline: str | None = Field(default=None, max_length=160)
    brand_colors: dict[str, str] | None = None
    welcome_messages: dict[str, str] | None = None
    suggested_questions: dict[str, list[str]] | None = None
    supported_languages: list[Literal["en", "mr", "hi"]] | None = None
    ai_provider: Literal["auto", "gemini", "openai", "local_grounded"] | None = None
    widget_allowed_origins: str | None = Field(default=None, max_length=1000)
    retention_days_analytics: int | None = Field(default=None, ge=7, le=3650)
    retention_days_leads_chats: int | None = Field(default=None, ge=30, le=3650)
