
from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TripCreate(BaseModel):
    # These fields remain optional because a trip can begin
    # as a conversation before all details are known.
    title: str | None = None
    origin: str | None = None
    destination: str | None = None
    duration_days: int | None = Field(default=None, gt=0)
    description: str | None = None

    start_date: date | None = None
    end_date: date | None = None
    date_flexibility: str | None = Field(default=None, max_length=50)

    budget_amount: Decimal | None = Field(default=None, ge=0)
    budget_currency: str = Field(default="INR", min_length=3, max_length=3)

    travelers_count: int | None = Field(default=None, gt=0)
    transport_preference: str | None = Field(default=None, max_length=50)
    accommodation_preference: str | None = Field(default=None, max_length=100)

    preferences: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_trip_dates(self):
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("end_date cannot be before start_date")
        return self


class TripUpdate(BaseModel):
    # Every field is optional for PATCH requests.
    title: str | None = None
    origin: str | None = None
    destination: str | None = None
    duration_days: int | None = Field(default=None, gt=0)
    description: str | None = None

    start_date: date | None = None
    end_date: date | None = None
    date_flexibility: str | None = Field(default=None, max_length=50)

    budget_amount: Decimal | None = Field(default=None, ge=0)
    budget_currency: str | None = Field(
        default=None, min_length=3, max_length=3
    )

    travelers_count: int | None = Field(default=None, gt=0)
    transport_preference: str | None = Field(default=None, max_length=50)
    accommodation_preference: str | None = Field(default=None, max_length=100)

    preferences: list[str] | None = None

    @model_validator(mode="after")
    def validate_trip_dates(self):
        # Validate the date range here only when both dates are supplied.
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("end_date cannot be before start_date")
        return self


class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID

    title: str | None
    origin: str | None
    destination: str | None
    duration_days: int | None
    description: str | None

    start_date: date | None
    end_date: date | None
    date_flexibility: str | None

    budget_amount: Decimal | None
    budget_currency: str

    travelers_count: int | None
    transport_preference: str | None
    accommodation_preference: str | None

    preferences: list[str]
