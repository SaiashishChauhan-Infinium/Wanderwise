
from urllib.parse import quote


def build_activity_actions(
    location: str | None,
) -> list[dict[str, str]]:
    """Build useful, location-based actions without inventing URLs."""
    if not location or not location.strip():
        return []

    destination = quote(location.strip(), safe="")

    return [
        {
            "type": "map",
            "label": "View on Maps",
            "url": (
                "https://www.google.com/maps/search/"
                f"?api=1&query={destination}"
            ),
        },
        {
            "type": "directions",
            "label": "Get Directions",
            "url": (
                "https://www.google.com/maps/dir/"
                f"?api=1&destination={destination}"
            ),
        },
    ]
