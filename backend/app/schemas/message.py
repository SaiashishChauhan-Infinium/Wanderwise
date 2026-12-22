from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


SupportedLanguage = Literal["en", "hi", "mr"]


class MessageCreate(BaseModel):
    content: str = Field(min_length=1)
    response_language: SupportedLanguage | None = None


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    trip_id: UUID
    role: str
    content: str
    created_at: datetime