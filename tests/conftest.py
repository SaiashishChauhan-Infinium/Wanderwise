
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db
from app.main import app


TEST_DATABASE_URL = os.getenv("DATABASE_URL", "")

if not TEST_DATABASE_URL or "ai_travel_planner_test" not in TEST_DATABASE_URL:
    raise RuntimeError(
        "Tests require DATABASE_URL to point to ai_travel_planner_test."
    )

test_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)

TestSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


def clear_test_database():
    # Only the dedicated test database is permitted here.
    table_names = [table.name for table in Base.metadata.sorted_tables]

    if table_names:
        quoted_names = ", ".join(f'"{name}"' for name in table_names)
        with test_engine.begin() as connection:
            connection.execute(
                text(f"TRUNCATE TABLE {quoted_names} CASCADE")
            )


@pytest.fixture(autouse=True)
def isolate_test_data():
    clear_test_database()
    yield
    clear_test_database()


@pytest.fixture
def db_session():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    email = "regression-test@example.com"
    password = "RegressionPassword123!"

    register_response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
