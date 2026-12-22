from uuid import UUID

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    is_active: bool

    full_name: str | None
    home_city: str | None
    travel_style: str | None
    preferred_transport: str | None
    preferred_accommodation: str | None

    default_budget_amount: Decimal | None
    default_budget_currency: str
    travel_interests: list[str]


class UserProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=150)
    home_city: str | None = Field(default=None, max_length=150)

    travel_style: Literal["budget", "balanced", "luxury"] | None = None

    preferred_transport: Literal[
        "flight",
        "train",
        "bus",
        "car",
        "motorcycle",
        "mixed",
        "no_preference",
    ] | None = None

    preferred_accommodation: Literal[
        "budget_hotel",
        "comfortable_hotel",
        "luxury_hotel",
        "hostel",
        "resort",
        "homestay",
        "no_preference",
    ] | None = None

    default_budget_amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    default_budget_currency: str | None = Field(default=None, min_length=3, max_length=3)

    travel_interests: list[str] | None = Field(default=None, max_length=20)

    @field_validator("default_budget_currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        return value.upper() if value else value

    @field_validator("full_name", "home_city")
    @classmethod
    def normalize_text(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None

    @field_validator("travel_interests")
    @classmethod
    def normalize_interests(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return value

        cleaned = list(dict.fromkeys(
            item.strip().lower()
            for item in value
            if item.strip()
        ))

        if len(cleaned) > 20:
            raise ValueError("You can select at most 20 travel interests.")

        if any(len(item) > 50 for item in cleaned):
            raise ValueError("Each travel interest must be 50 characters or fewer.")

        return cleaned