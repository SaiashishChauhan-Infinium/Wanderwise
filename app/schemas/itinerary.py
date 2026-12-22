from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ItineraryItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    trip_id: UUID
    day_number: int
    date: str | None
    time: str | None
    title: str
    description: str
    location: str | None
    created_at: datetime
    updated_at: datetime

    actions: list[dict[str, str]] = Field(default_factory=list)