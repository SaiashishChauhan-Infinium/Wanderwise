from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

from app.services.planning_service import PlanningService


def run_check(name, itinerary, expected_deletes):
    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value = query

    result = SimpleNamespace(itinerary=itinerary)

    PlanningService._save_itinerary(
        object(),
        trip_id=uuid4(),
        planning_result=result,
        db=db,
    )

    actual_deletes = query.filter.return_value.delete.call_count
    assert actual_deletes == expected_deletes, (
        f"{name}: expected {expected_deletes} deletes, got {actual_deletes}"
    )
    print(f"PASS: {name}")


run_check("None itinerary preserves existing data", None, 0)
run_check(
    "Empty itinerary preserves existing data",
    SimpleNamespace(days=[]),
    0,
)
run_check(
    "Days without activities preserve existing data",
    SimpleNamespace(days=[SimpleNamespace(day=1, date=None, activities=[])]),
    0,
)


def test_successful_replacement():
    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value = query

    activity = SimpleNamespace(
        time="09:00",
        title="Visit the beach",
        description="Enjoy a morning walk.",
        location="Goa",
    )
    day = SimpleNamespace(day=1, date=None, activities=[activity])
    result = SimpleNamespace(itinerary=SimpleNamespace(days=[day]))

    PlanningService._save_itinerary(
        object(),
        trip_id=uuid4(),
        planning_result=result,
        db=db,
    )

    query.filter.return_value.delete.assert_called_once_with(
        synchronize_session=False
    )
    db.add_all.assert_called_once()
    db.commit.assert_called_once()
    print("PASS: Valid itinerary replaces existing data")


def test_failed_replacement_rolls_back():
    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value = query
    db.add_all.side_effect = RuntimeError("Simulated database failure")

    activity = SimpleNamespace(
        time="09:00",
        title="Visit the beach",
        description="Enjoy a morning walk.",
        location="Goa",
    )
    day = SimpleNamespace(day=1, date=None, activities=[activity])
    result = SimpleNamespace(itinerary=SimpleNamespace(days=[day]))

    try:
        PlanningService._save_itinerary(
            object(),
            trip_id=uuid4(),
            planning_result=result,
            db=db,
        )
    except RuntimeError as exc:
        assert str(exc) == "Simulated database failure"
    else:
        raise AssertionError("Expected the database failure to propagate")

    db.rollback.assert_called_once()
    print("PASS: Failed replacement rolls back")


test_successful_replacement()
test_failed_replacement_rolls_back()
