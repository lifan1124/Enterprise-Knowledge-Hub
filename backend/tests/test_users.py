from uuid import uuid4


def test_list_users(client, admin_headers):
    response = client.get(
        "/api/v1/users/",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) >= 2
    emails = [user["email"] for user in response.json()]
    assert "admin@example.com" in emails
    assert "editor@example.com" in emails


def test_get_user_detail(client, admin_headers):
    response = client.get(
        "/api/v1/users/user_001",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["email"] == "admin@example.com"
    assert response.json()["name"] == "Admin"


def test_get_user_detail_not_found(client, admin_headers):
    response = client.get(
        "/api/v1/users/user_999",
        headers=admin_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_create_user(client, admin_headers):
    email = f"newmember-{uuid4().hex}@example.com"
    response = client.post(
        "/api/v1/users/",
        headers=admin_headers,
        json={"email": email, "name": "New Member"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == email
    assert response.json()["name"] == "New Member"


def test_admin_can_create_login_ready_user(client, admin_headers):
    response = client.post(
        "/api/v1/users/",
        headers=admin_headers,
        json={
            "email": "neweditor@example.com",
            "name": "New Editor",
            "password": "EditorPassword123",
            "role": "editor",
        },
    )

    assert response.status_code == 200
    assert response.json()["role"] == "editor"

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "neweditor@example.com",
            "password": "EditorPassword123",
        },
    )
    assert login_response.status_code == 200


def test_create_user_duplicate_email(client, admin_headers):
    response = client.post(
        "/api/v1/users/",
        headers=admin_headers,
        json={
            "email": "admin@example.com",
            "name": "Another Admin",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "User email already exists"


def test_member_cannot_list_users(client):
    email = f"member-{uuid4().hex}@example.com"

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "name": "Member User",
        },
    )

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "password123",
        },
    )

    response = client.get(
        "/api/v1/users/",
        headers={
            "Authorization": (
                f"Bearer {login_response.json()['access_token']}"
            )
        },
    )

    assert response.status_code == 403


def test_get_current_user_profile(client):
    email = f"profile-{uuid4().hex}@example.com"

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "name": "Profile User",
        },
    )

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "password123",
        },
    )

    token = login_response.json()["access_token"]
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == email
    assert response.json()["name"] == "Profile User"


def test_get_current_user_profile_requires_login(client):
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401
