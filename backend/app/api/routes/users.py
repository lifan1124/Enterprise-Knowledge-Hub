from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.core.security import get_current_user
from app.db.session import get_db
from app.models import User
from app.services.audit_service import record_audit_log
from app.schemas.user import (
    PasswordChangeRequest,
    PasswordResetRequest,
    UserAdminUpdate,
    UserCreate,
    UserPublic,
)
from app.services.user_service import (
    change_password,
    create_user,
    get_user_by_id,
    get_user_list,
    reset_user_password,
    update_user_admin,
)

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.get("/", response_model=list[UserPublic])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    return get_user_list(db)


@router.post("/", response_model=UserPublic)
def create_user_item(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    user = create_user(
        db=db,
        email=str(payload.email),
        name=payload.name,
        password=payload.password,
        role=payload.role,
    )

    if user is None:
        raise HTTPException(
            status_code=400,
            detail="User email already exists",
        )

    record_audit_log(
        db,
        action="user.create",
        entity_type="user",
        entity_id=user.id,
        actor_id=current_user.id,
        detail=f"role={user.role}",
    )
    db.commit()
    return user


@router.get("/me", response_model=UserPublic)
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.put("/me/password")
def change_current_user_password(
    payload: PasswordChangeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    change_password(
        user=current_user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )

    db.commit()

    record_audit_log(
        db,
        action="user.password.change",
        entity_type="user",
        entity_id=current_user.id,
        actor_id=current_user.id,
    )
    db.commit()

    return {"message": "Password changed successfully"}


@router.put("/{user_id}", response_model=UserPublic)
def update_user_item(
    user_id: str,
    payload: UserAdminUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    user = update_user_admin(
        db=db,
        user_id=user_id,
        role=payload.role,
        is_active=payload.is_active,
        actor_id=current_user.id,
    )
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    record_audit_log(
        db,
        action="user.update",
        entity_type="user",
        entity_id=user.id,
        actor_id=current_user.id,
        detail=f"role={user.role}; active={user.is_active}",
    )
    db.commit()
    return user


@router.put("/{user_id}/password")
def reset_user_password_item(
    user_id: str,
    payload: PasswordResetRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    user = reset_user_password(db, user_id, payload.new_password)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    record_audit_log(
        db,
        action="user.password.reset",
        entity_type="user",
        entity_id=user.id,
        actor_id=current_user.id,
    )
    db.commit()
    return {"message": "Password reset successfully"}


@router.get("/{user_id}", response_model=UserPublic)
def get_user_detail(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    user = get_user_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return user
