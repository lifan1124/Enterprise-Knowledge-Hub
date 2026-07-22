def test_admin_can_update_user_and_reset_password(client, admin_headers):
    created = client.post(
        "/api/v1/users/",
        headers=admin_headers,
        json={
            "email": "managed@example.com",
            "name": "Managed User",
            "password": "InitialPass123",
            "role": "editor",
        },
    ).json()

    update_response = client.put(
        f"/api/v1/users/{created['id']}",
        headers=admin_headers,
        json={"role": "member", "is_active": False},
    )
    assert update_response.status_code == 200
    assert update_response.json()["is_active"] is False

    reset_response = client.put(
        f"/api/v1/users/{created['id']}/password",
        headers=admin_headers,
        json={"new_password": "ResetPass123"},
    )
    assert reset_response.status_code == 200


def test_restore_document_version(client, editor_headers):
    created = client.post(
        "/api/v1/documents/",
        headers=editor_headers,
        json={
            "title": "Restore policy",
            "category": "Test",
            "summary": "Original summary",
            "content": "Original content",
        },
    ).json()
    client.put(
        f"/api/v1/documents/{created['id']}",
        headers=editor_headers,
        json={
            "title": "Restore policy",
            "category": "Test",
            "summary": "Updated summary",
            "content": "Updated content",
        },
    )

    response = client.post(
        f"/api/v1/documents/{created['id']}/versions/1/restore",
        headers=editor_headers,
    )
    assert response.status_code == 200
    assert response.json()["content"] == "Original content"


def test_replace_and_download_document_file(client, editor_headers, tmp_path):
    from app.core.config import settings

    original_upload_dir = settings.UPLOAD_DIR
    settings.UPLOAD_DIR = str(tmp_path)
    try:
        uploaded = client.post(
            "/api/v1/documents/upload",
            headers=editor_headers,
            files={"file": ("first.txt", b"First document", "text/plain")},
        ).json()

        replaced = client.put(
            f"/api/v1/documents/{uploaded['id']}/file",
            headers=editor_headers,
            files={"file": ("second.txt", b"Second document", "text/plain")},
        )
        assert replaced.status_code == 200
        assert replaced.json()["original_filename"] == "second.txt"

        downloaded = client.get(
            f"/api/v1/documents/{uploaded['id']}/download",
            headers=editor_headers,
        )
        assert downloaded.status_code == 200
        assert downloaded.content == b"Second document"
    finally:
        settings.UPLOAD_DIR = original_upload_dir


def test_admin_can_read_audit_logs(client, admin_headers):
    client.post(
        "/api/v1/documents/",
        headers=admin_headers,
        json={
            "title": "Audited policy",
            "category": "Test",
            "summary": "Audit summary",
            "content": "Audit content",
        },
    )

    response = client.get("/api/v1/audit-logs/", headers=admin_headers)
    assert response.status_code == 200
    log = next(
        log for log in response.json()
        if log["action"] == "document.create"
    )
    assert log["actor_name"] == "Admin"
    assert log["entity_name"] == "Audited policy"
