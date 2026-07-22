from sqlalchemy.orm import Session

from app.services.document_service import get_document_list
from app.services.user_service import get_user_list


def get_dashboard_summary(db: Session):
    users = get_user_list(db)
    documents = get_document_list(db)

    category_map = {}
    for document in documents:
        category = document["category"]
        category_map[category] = category_map.get(category, 0) + 1

    top_categories = [
        {
            "category": category,
            "count": count,
        }
        for category, count in sorted(category_map.items())
    ]

    recent_documents = documents[:2]

    return {
        "document_count": len(documents),
        "user_count": len(users),
        "category_count": len(category_map),
        "ai_question_count": 0,
        "recent_documents": recent_documents,
        "top_categories": top_categories,
    }
