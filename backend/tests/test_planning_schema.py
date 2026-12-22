
import pytest
from pydantic import ValidationError

from app.schemas.planning import (
    TripDetails,
    TripPlanningResult,
)


def test_trip_details_accepts_complete_planning_data():
    details = TripDetails(
        origin="Pune",
        destination="Goa",
        duration_days=3,
        travel_dates="2026-12-15 to 2026-12-17",
        budget="INR 30000",
        travelers=3,
        preferences=["beaches", "local food"],
        transport_preference="flight",
        accommodation_preference="comfortable_hotel",
    )

    assert details.origin == "Pune"
    assert details.destination == "Goa"
    assert details.travelers == 3
    assert details.transport_preference == "flight"
    assert details.accommodation_preference == "comfortable_hotel"


def test_trip_details_accepts_null_for_unknown_optional_values():
    details = TripDetails(
        origin=None,
        destination="Goa",
        duration_days=None,
        travel_dates=None,
        budget=None,
        travelers=None,
        preferences=[],
        transport_preference=None,
        accommodation_preference=None,
    )

    assert details.destination == "Goa"
    assert details.origin is None
    assert details.preferences == []


def test_trip_details_rejects_missing_required_properties():
    with pytest.raises(ValidationError):
        TripDetails(
            destination="Goa",
            preferences=[],
        )


def test_planning_result_accepts_needs_clarification():
    result = TripPlanningResult(
        status="needs_clarification",
        response_message="What dates are you planning to travel?",
        questions=[
            {
                "id": "travel_dates",
                "question": "What dates are you planning to travel?",
            }
        ],
        trip_details=TripDetails(
            origin=None,
            destination="Goa",
            duration_days=None,
            travel_dates=None,
            budget=None,
            travelers=None,
            preferences=[],
            transport_preference=None,
            accommodation_preference=None,
        ),
        itinerary=None,
    )

    assert result.status == "needs_clarification"
    assert len(result.questions) == 1
    assert result.itinerary is None
