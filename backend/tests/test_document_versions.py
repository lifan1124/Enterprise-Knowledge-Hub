def test_document_versions_include_previous_content(
    client,
    editor_headers,
):
    created = client.post(
        "/api/v1/documents/",
        headers=editor_headers,
        json={
            "title": "Versioned policy",
            "category": "Test",
            "summary": "Original summary",
            "content": "Original content",
        },
    ).json()

    update_response = client.put(
        f"/api/v1/documents/{created['id']}",
        headers=editor_headers,
        json={
            "title": "Versioned policy",
            "category": "Test",
            "summary": "Updated summary",
            "content": "Updated content",
        },
    )
    assert update_response.status_code == 200

    response = client.get(
        f"/api/v1/documents/{created['id']}/versions",
        headers=editor_headers,
    )

    assert response.status_code == 200
    assert response.json()[0]["version_number"] == 1
    assert response.json()[0]["content"] == "Original content"
