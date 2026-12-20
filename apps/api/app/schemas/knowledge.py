from datetime import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field


class DocumentWebsiteCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    url: str = Field(min_length=8, max_length=600)
    category: str = Field(default="company", max_length=64)
    verification_status: str = Field(default="verified", max_length=32)


class DocumentToggleRequest(BaseModel):
    is_active: bool


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    filename: str
    source_type: str
    source_url: str
    category: str
    verification_status: str
    status: str
    is_active: bool
    version: int
    content_hash: str
    raw_text_length: int
    chunk_count: int
    error_message: str | None
    last_indexed_at: datetime | None
    created_at: datetime
    updated_at: datetime
