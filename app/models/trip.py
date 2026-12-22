import uuid
from datetime import datetime, timezone

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Trip(Base):
    __tablename__ = "trips"

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    user: Mapped["User | None"] = relationship(
        "User",
        back_populates="trips",
    )
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    title: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    origin: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    destination: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    duration_days: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    start_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    end_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    date_flexibility: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    budget_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True,
    )

    budget_currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="INR",
        server_default="INR",
    )

    travelers_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    transport_preference: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    accommodation_preference: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    preferences: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default="[]",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    messages: Mapped[list["TripMessage"]] = relationship(
        "TripMessage",
        back_populates="trip",
        cascade="all, delete-orphan",
    )

    itinerary_items: Mapped[list["ItineraryItem"]] = relationship(
        "ItineraryItem",
        back_populates="trip",
        cascade="all, delete-orphan",
    )