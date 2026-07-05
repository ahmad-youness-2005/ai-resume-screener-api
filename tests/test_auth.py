def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_signup_and_login(client):
    signup_payload = {
        "first_name": "Ahmad",
        "last_name": "Younes",
        "email": "ahmadyounes@example.com",
        "password": "Ahmad123abc",
    }

    signup_response = client.post("/auth/signup", json=signup_payload)
    assert signup_response.status_code == 201
    signup_data = signup_response.json()
    assert signup_data["access_token"]
    assert signup_data["user"]["email"] == "ahmadyounes@example.com"

    login_response = client.post(
        "/auth/login",
        json={"email": "ahmadyounes@example.com", "password": "Ahmad123abc"},
    )
    assert login_response.status_code == 200
    assert login_response.json()["access_token"]


def test_signup_rejects_short_password(client):
    response = client.post(
        "/auth/signup",
        json={
            "first_name": "Ahmad",
            "last_name": "Younes",
            "email": "ahmadyounes@example.com",
            "password": "short",
        },
    )
    assert response.status_code == 422


def test_get_me(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "ahmadyounes@example.com"


def test_protected_route_requires_auth(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
