from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import User


def _get_next_user_id(db: Session) -> str:
    user_ids = db.scalars(select(User.id)).all()
    numbers = []

    for user_id in user_ids:
        suffix = user_id.removeprefix("user_")
        if suffix.isdigit():
            numbers.append(int(suffix))

    return f"user_{max(numbers, default=0) + 1:03d}"


def get_user_list(db: Session):
    return db.scalars(select(User)).all()


def get_user_by_id(db: Session, user_id: str):
    return db.get(User, user_id)


def create_user(
    db: Session,
    email: str,
    name: str,
    password: str | None = None,
    role: str = "member",
):
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user is not None:
        return None

    new_user = User(
        id=_get_next_user_id(db),
        email=str(email),
        name=name,
        hashed_password=hash_password(password) if password else "",
        is_active=True,
        role=role,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def change_password(
    user: User,
    current_password: str,
    new_password: str,
):
    if not user.hashed_password:
        raise HTTPException(
            status_code=400,
            detail="Password is not configured",
        )

    if not verify_password(
        current_password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect",
        )

    user.hashed_password = hash_password(new_password)
    return user


def update_user_admin(
    db: Session,
    user_id: str,
    role: str,
    is_active: bool,
    actor_id: str,
):
    user = db.get(User, user_id)
    if user is None:
        return None

    if user.id == actor_id and (role != "admin" or not is_active):
        raise HTTPException(
            status_code=400,
            detail="Administrators cannot remove their own admin access",
        )

    user.role = role
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user


def reset_user_password(
    db: Session,
    user_id: str,
    new_password: str,
):
    user = db.get(User, user_id)
    if user is None:
        return None

    user.hashed_password = hash_password(new_password)
    db.commit()
    db.refresh(user)
    return user
