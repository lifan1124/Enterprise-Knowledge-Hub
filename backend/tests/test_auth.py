from uuid import uuid4


def _register_and_login(client, password="password123"):
    email = f"auth-{uuid4().hex}@example.com"

    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "name": "Auth User",
        },
    )
    assert register_response.status_code == 200

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    return email, {"Authorization": f"Bearer {token}"}


def test_seed_admin_can_login(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@example.com",
            "password": "Admin123456",
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == "admin@example.com"
    assert response.json()["access_token"]


def test_register_and_login(client):
    _, headers = _register_and_login(client)
    assert headers["Authorization"].startswith("Bearer ")


def test_login_wrong_password(client):
    email, _ = _register_and_login(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "wrong-password",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_change_password(client):
    email, headers = _register_and_login(client)

    response = client.put(
        "/api/v1/users/me/password",
        headers=headers,
        json={
            "current_password": "password123",
            "new_password": "newpassword123",
        },
    )

    assert response.status_code == 200

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "newpassword123",
        },
    )
    assert login_response.status_code == 200


def test_logout_revokes_token(client):
    _, headers = _register_and_login(client)

    logout_response = client.post(
        "/api/v1/auth/logout",
        headers=headers,
    )
    assert logout_response.status_code == 200

    current_user_response = client.get(
        "/api/v1/users/me",
        headers=headers,
    )
    assert current_user_response.status_code == 401


def test_login_short_password(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "user@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_register_invalid_email(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "not-an-email",
            "password": "password123",
            "name": "New User",
        },
    )

    assert response.status_code == 422
