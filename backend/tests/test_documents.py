def test_list_documents(client):
    response = client.get("/api/v1/documents/")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert len(body["items"]) == 3
    titles = {document["title"] for document in body["items"]}
    assert "Employee Handbook" in titles
    assert "Finance Reimbursement Policy" in titles
    assert "IT Security Guidelines" in titles


def test_filter_documents_by_category(client):
    response = client.get(
        "/api/v1/documents/",
        params={"category": "HR"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["category"] == "HR"


def test_filter_documents_by_keyword(client):
    response = client.get(
        "/api/v1/documents/",
        params={"keyword": "Security"},
    )

    assert response.status_code == 200
    assert response.json()["items"][0]["title"] == "IT Security Guidelines"


def test_document_pagination_and_sorting(client):
    response = client.get(
        "/api/v1/documents/",
        params={
            "page": 1,
            "page_size": 2,
            "sort_by": "title",
            "sort_order": "asc",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert body["pages"] == 2
    assert len(body["items"]) == 2
    assert body["items"][0]["title"] == "Employee Handbook"


def test_list_document_categories(client):
    response = client.get("/api/v1/documents/categories")

    assert response.status_code == 200
    assert response.json() == ["Finance", "HR", "IT"]


def test_get_document_detail(client):
    response = client.get("/api/v1/documents/doc_001")

    assert response.status_code == 200
    assert response.json()["title"] == "Employee Handbook"
    assert response.json()["category"] == "HR"


def test_get_document_detail_not_found(client):
    response = client.get("/api/v1/documents/doc_999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


def test_write_document_requires_login(client):
    response = client.post(
        "/api/v1/documents/",
        json={
            "title": "Protected Document",
            "category": "Test",
            "summary": "Protected summary.",
            "content": "Protected content.",
        },
    )

    assert response.status_code == 401


def test_create_document_can_be_queried(client, editor_headers):
    headers = editor_headers
    response = client.post(
        "/api/v1/documents/",
        headers=headers,
        json={
            "title": "Remote Work Policy",
            "category": "HR",
            "summary": "Rules for remote work.",
            "content": "Employees may apply for remote work.",
            "visibility": "public",
        },
    )

    assert response.status_code == 200
    created = response.json()

    detail_response = client.get(
        f"/api/v1/documents/{created['id']}"
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["title"] == "Remote Work Policy"


def test_update_document(client, editor_headers):
    headers = editor_headers
    created = client.post(
        "/api/v1/documents/",
        headers=headers,
        json={
            "title": "Draft Policy",
            "category": "HR",
            "summary": "Draft summary.",
            "content": "Draft content.",
        },
    ).json()

    response = client.put(
        f"/api/v1/documents/{created['id']}",
        headers=headers,
        json={
            "title": "Published Policy",
            "category": "Operations",
            "summary": "Published summary.",
            "content": "Published content.",
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Published Policy"


def test_update_document_not_found(client, editor_headers):
    headers = editor_headers
    response = client.put(
        "/api/v1/documents/doc_999999",
        headers=headers,
        json={
            "title": "Missing",
            "category": "HR",
            "summary": "Missing summary.",
            "content": "Missing content.",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


def test_delete_document(client, editor_headers):
    headers = editor_headers
    created = client.post(
        "/api/v1/documents/",
        headers=headers,
        json={
            "title": "Temporary Document",
            "category": "Test",
            "summary": "Temporary summary.",
            "content": "Temporary content.",
        },
    ).json()

    response = client.delete(
        f"/api/v1/documents/{created['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["deleted_id"] == created["id"]

    detail_response = client.get(
        f"/api/v1/documents/{created['id']}"
    )
    assert detail_response.status_code == 404


def test_upload_text_document(
    client,
    editor_headers,
    tmp_path,
):
    from app.core.config import settings

    original_upload_dir = settings.UPLOAD_DIR
    settings.UPLOAD_DIR = str(tmp_path)

    try:
        response = client.post(
            "/api/v1/documents/upload",
            headers=editor_headers,
            data={"category": "HR"},
            files={
                "file": (
                    "policy.txt",
                    b"Uploaded policy content",
                    "text/plain",
                )
            },
        )

        assert response.status_code == 200
        assert response.json()["filename"] == "policy.txt"
        assert response.json()["processing_status"] == "completed"

        detail_response = client.get(
            f"/api/v1/documents/{response.json()['id']}"
        )
        assert detail_response.status_code == 200
        assert detail_response.json()["category"] == "HR"
        assert detail_response.json()["content"] == "Uploaded policy content"
    finally:
        settings.UPLOAD_DIR = original_upload_dir


def test_batch_upload_reports_each_file_result(client, editor_headers, tmp_path):
    from app.core.config import settings

    original_upload_dir = settings.UPLOAD_DIR
    settings.UPLOAD_DIR = str(tmp_path)

    try:
        response = client.post(
            "/api/v1/documents/upload/batch",
            headers=editor_headers,
            data={"category": "HR"},
            files=[
                ("files", ("first.txt", b"First uploaded policy", "text/plain")),
                ("files", ("second.txt", b"Second uploaded policy", "text/plain")),
                ("files", ("unsupported.exe", b"invalid", "application/octet-stream")),
            ],
        )

        assert response.status_code == 200
        body = response.json()
        assert body["uploaded_count"] == 2
        assert body["failed_count"] == 1
        assert body["items"][0]["processing_status"] == "completed"
        assert body["items"][2]["error"] == "Only .txt, .pdf, and .docx files are supported"
    finally:
        settings.UPLOAD_DIR = original_upload_dir


def test_delete_document_not_found(client, editor_headers):
    headers = editor_headers
    response = client.delete(
        "/api/v1/documents/doc_999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"
