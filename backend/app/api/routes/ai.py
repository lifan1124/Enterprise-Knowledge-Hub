from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_optional_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.ai import AskRequest, AskResponse
from app.services.ai_service import build_answer

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/ask", response_model=AskResponse)
def ask_question(
    payload: AskRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    return build_answer(
        db=db,
        question=payload.question,
        category=payload.category,
        user_id=current_user.id if current_user else None,
        is_admin=bool(current_user and current_user.role == "admin"),
    )
