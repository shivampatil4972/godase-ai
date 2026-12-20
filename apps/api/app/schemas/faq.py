from datetime import datetime
from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field


class FAQCreateRequest(BaseModel):
    question: str = Field(min_length=5, max_length=1000)
    answer: str = Field(min_length=5, max_length=4000)
    language: Literal["en", "mr", "hi"] = "en"
    category: str = Field(default="general", max_length=64)
    is_published: bool = True
    source_url: str = Field(default="", max_length=500)
    display_order: int = 0


class FAQUpdateRequest(BaseModel):
    question: str | None = Field(default=None, min_length=5, max_length=1000)
    answer: str | None = Field(default=None, min_length=5, max_length=4000)
    language: Literal["en", "mr", "hi"] | None = None
    category: str | None = Field(default=None, max_length=64)
    is_published: bool | None = None
    source_url: str | None = Field(default=None, max_length=500)
    display_order: int | None = None


class FAQResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    question: str
    answer: str
    language: str
    category: str
    is_published: bool
    source_url: str
    display_order: int
    created_at: datetime
    updated_at: datetime
