
from unittest.mock import patch

from app.schemas.planning import (
    TripDetails,
    TripPlanningResult,
    TripItinerary,
    ItineraryDay,
    ItineraryActivity,
)


def completed_plan():
    return TripPlanningResult(
        status="completed",
        response_message="Here is your Goa itinerary.",
        questions=[],
        trip_details=TripDetails(
            origin="Pune",
            destination="Goa",
            duration_days=2,
            travel_dates=None,
            budget="INR 20000",
            travelers=2,
            preferences=["beaches"],
            transport_preference="flight",
            accommodation_preference="comfortable_hotel",
        ),
        itinerary=TripItinerary(
            days=[
                ItineraryDay(
                    day=1,
                    date=None,
                    activities=[
                        ItineraryActivity(
                            time="09:00",
                            title="Visit the beach",
                            description="Enjoy a relaxing morning by the sea.",
                            location="Calangute Beach",
                        )
                    ],
                )
            ]
        ),
    )


def test_message_endpoint_calls_planning_service(client, auth_headers):
    trip_response = client.post(
        "/api/v1/trips/",
        headers=auth_headers,
        json={"title": "Planning Test", "destination": "Goa"},
    )
    assert trip_response.status_code == 200
    trip_id = trip_response.json()["id"]

    with patch(
        "app.api.routes.trips.PlanningService.process_message",
        return_value=completed_plan(),
    ) as mocked_process:
        response = client.post(
            f"/api/v1/trips/{trip_id}/message",
            headers=auth_headers,
            json={"content": "Plan a beach trip to Goa"},
        )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    mocked_process.assert_called_once()


def test_messages_endpoint_returns_saved_messages(client, auth_headers):
    trip_response = client.post(
        "/api/v1/trips/",
        headers=auth_headers,
        json={"title": "Messages Test", "destination": "Goa"},
    )
    trip_id = trip_response.json()["id"]

    response = client.get(
        f"/api/v1/trips/{trip_id}/messages",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_itinerary_endpoint_returns_saved_items(client, auth_headers):
    trip_response = client.post(
        "/api/v1/trips/",
        headers=auth_headers,
        json={"title": "Itinerary Test", "destination": "Goa"},
    )
    trip_id = trip_response.json()["id"]

    response = client.get(
        f"/api/v1/trips/{trip_id}/itinerary",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)
