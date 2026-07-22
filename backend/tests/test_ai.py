def test_ask_question_uses_knowledge_result(client, monkeypatch):
    captured = {}

    def fake_build_answer(db, question, category, user_id, is_admin):
        captured.update(
            question=question,
            category=category,
            user_id=user_id,
            is_admin=is_admin,
        )
        return {
            "answer": "企业知识库中的费用报销政策要求审批。",
            "sources": [{"id": "doc_002", "title": "Finance Reimbursement Policy"}],
            "answer_mode": "knowledge_base",
        }

    monkeypatch.setattr(
        "app.api.routes.ai.build_answer",
        fake_build_answer,
    )

    response = client.post(
        "/api/v1/ai/ask",
        json={"question": "What is the expense policy?"},
    )

    assert response.status_code == 200
    assert response.json()["answer_mode"] == "knowledge_base"
    assert response.json()["sources"][0]["id"] == "doc_002"
    assert captured["question"] == "What is the expense policy?"


def test_ask_question_passes_category(client, monkeypatch):
    def fake_build_answer(db, question, category, user_id, is_admin):
        assert category == "Finance"
        return {
            "answer": "通用知识回答。",
            "sources": [],
            "answer_mode": "general",
        }

    monkeypatch.setattr(
        "app.api.routes.ai.build_answer",
        fake_build_answer,
    )

    response = client.post(
        "/api/v1/ai/ask",
        json={"question": "What is the expense policy?", "category": "Finance"},
    )

    assert response.status_code == 200
    assert response.json()["answer_mode"] == "general"
