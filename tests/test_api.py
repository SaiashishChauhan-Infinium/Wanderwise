
def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_registration_normalizes_email(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "  Regression-Test@Example.com  ",
            "password": "RegressionPassword123!",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "regression-test@example.com"


def test_duplicate_registration_is_rejected(client):
    payload = {
        "email": "duplicate@example.com",
        "password": "RegressionPassword123!",
    }

    assert client.post("/api/v1/auth/register", json=payload).status_code == 201

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 409


def test_login_returns_access_token(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "login-test@example.com",
            "password": "RegressionPassword123!",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "login-test@example.com",
            "password": "RegressionPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_invalid_login_is_rejected(client):
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "missing@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_trip_endpoints_require_authentication(client):
    response = client.get("/api/v1/trips/")

    assert response.status_code == 401


def test_trip_create_list_update_and_delete(client, auth_headers):
    headers = auth_headers

    create_response = client.post(
        "/api/v1/trips/",
        headers=headers,
        json={
            "title": "Regression Test Trip",
            "origin": "Pune",
            "destination": "Goa",
            "duration_days": 3,
            "budget_amount": 30000,
            "budget_currency": "INR",
            "travelers_count": 3,
            "transport_preference": "flight",
            "accommodation_preference": "comfortable_hotel",
            "preferences": ["beaches", "nightlife"],
        },
    )

    assert create_response.status_code == 200
    trip = create_response.json()
    trip_id = trip["id"]

    assert trip["origin"] == "Pune"
    assert trip["destination"] == "Goa"
    assert trip["travelers_count"] == 3

    list_response = client.get("/api/v1/trips/", headers=headers)

    assert list_response.status_code == 200
    assert any(item["id"] == trip_id for item in list_response.json())

    get_response = client.get(
        f"/api/v1/trips/{trip_id}",
        headers=headers,
    )
    assert get_response.status_code == 200

    update_response = client.patch(
        f"/api/v1/trips/{trip_id}",
        headers=headers,
        json={"title": "Updated Goa Trip"},
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Updated Goa Trip"

    delete_response = client.delete(
        f"/api/v1/trips/{trip_id}",
        headers=headers,
    )
    assert delete_response.status_code == 204

    missing_response = client.get(
        f"/api/v1/trips/{trip_id}",
        headers=headers,
    )
    assert missing_response.status_code == 404


def test_user_cannot_access_another_users_trip(client, auth_headers):
    create_response = client.post(
        "/api/v1/trips/",
        headers=auth_headers,
        json={"title": "Private Trip", "destination": "Goa"},
    )
    assert create_response.status_code == 200
    trip_id = create_response.json()["id"]

    second_email = "second-user@example.com"
    password = "RegressionPassword123!"

    register_response = client.post(
        "/api/v1/auth/register",
        json={"email": second_email, "password": password},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": second_email, "password": password},
    )
    assert login_response.status_code == 200

    second_headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    response = client.get(
        f"/api/v1/trips/{trip_id}",
        headers=second_headers,
    )

    assert response.status_code == 404


def test_trip_rejects_end_date_before_start_date(client, auth_headers):
    response = client.post(
        "/api/v1/trips/",
        headers=auth_headers,
        json={
            "origin": "Pune",
            "destination": "Goa",
            "start_date": "2026-12-17",
            "end_date": "2026-12-15",
        },
    )

    assert response.status_code == 422


def test_profile_can_be_read_and_updated(client, auth_headers):
    profile_response = client.get(
        "/api/v1/auth/profile",
        headers=auth_headers,
    )
    assert profile_response.status_code == 200

    update_response = client.patch(
        "/api/v1/auth/profile",
        headers=auth_headers,
        json={
            "home_city": "Pune",
            "preferred_transport": "flight",
            "preferred_accommodation": "comfortable_hotel",
            "travel_interests": ["Beaches", " Nightlife ", "beaches"],
        },
    )

    assert update_response.status_code == 200
    profile = update_response.json()

    assert profile["home_city"] == "Pune"
    assert profile["preferred_transport"] == "flight"
    assert profile["preferred_accommodation"] == "comfortable_hotel"
    assert profile["travel_interests"] == ["beaches", "nightlife"]
