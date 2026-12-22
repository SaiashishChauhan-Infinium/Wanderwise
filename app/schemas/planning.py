from typing import Literal
from pydantic import Field
from pydantic import BaseModel, ConfigDict


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ClarificationQuestion(StrictBaseModel):
    id: str
    question: str



class TripDetails(StrictBaseModel):
    origin: str | None
    destination: str | None
    duration_days: int | None
    travel_dates: str | None
    budget: str | None
    travelers: int | None
    preferences: list[str]
    transport_preference: str | None
    accommodation_preference: str | None


class ItineraryActivity(StrictBaseModel):
    time: str | None
    title: str
    description: str
    location: str | None


class ItineraryDay(StrictBaseModel):
    day: int
    date: str | None
    activities: list[ItineraryActivity]


class TripItinerary(StrictBaseModel):
    days: list[ItineraryDay]


class TripPlanningResult(StrictBaseModel):
    status: Literal["needs_clarification", "completed"]

    response_message: str

    questions: list[ClarificationQuestion]

    trip_details: TripDetails

    itinerary: TripItinerary | None