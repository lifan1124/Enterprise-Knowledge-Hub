def test_dashboard_summary(client):
    response = client.get("/api/v1/dashboard/summary")

    assert response.status_code == 200
    assert response.json()["document_count"] == 3
    assert response.json()["user_count"] == 2
    assert response.json()["category_count"] == 3
    assert response.json()["ai_question_count"] == 0
    assert len(response.json()["recent_documents"]) == 2
