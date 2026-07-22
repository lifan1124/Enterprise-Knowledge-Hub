from app.services import ai_service


def test_document_count_question_uses_database_overview(monkeypatch):
    monkeypatch.setattr(
        ai_service,
        "get_document_overview",
        lambda **_: {
            "document_count": 12,
            "category_counts": {"人力资源": 2, "财务管理": 2},
        },
    )
    monkeypatch.setattr(
        ai_service,
        "get_document_contexts",
        lambda **_: (_ for _ in ()).throw(AssertionError("should not search")),
    )

    result = ai_service.build_answer(
        db=object(),
        question="现在这个企业知识库一共有多少个文档？",
        is_admin=True,
    )

    assert result["answer_mode"] == "knowledge_base"
    assert result["sources"] == []
    assert "12 篇文档" in result["answer"]
    assert "人力资源 2 篇" in result["answer"]
