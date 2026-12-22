
from app.services.itinerary_links import build_activity_actions


def test_location_generates_map_and_directions_actions():
    actions = build_activity_actions("Baga Beach, Goa")

    assert [action["type"] for action in actions] == [
        "map",
        "directions",
    ]
    assert all(action["url"].startswith("https://") for action in actions)
    assert all(action["label"] for action in actions)


def test_missing_location_returns_no_actions():
    assert build_activity_actions(None) == []
    assert build_activity_actions("") == []
    assert build_activity_actions("   ") == []


def test_location_is_url_encoded():
    actions = build_activity_actions("Baga Beach, Goa")

    assert "%20" in actions[0]["url"]
    assert "Baga" in actions[0]["url"]
