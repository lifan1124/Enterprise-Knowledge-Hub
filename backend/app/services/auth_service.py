from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.models import User


def _get_next_user_id(db: Session) -> str:
    user_ids = db.scalars(select(User.id)).all()
    numbers = []

    for user_id in user_ids:
        suffix = user_id.removeprefix("user_")
        if suffix.isdigit():
            numbers.append(int(suffix))

    next_number = max(numbers, default=0) + 1
    return f"user_{next_number:03d}"


def register_user(
    db: Session,
    email: str,
    password: str,
    name: str,
):
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user is not None:
        return None

    new_user = User(
        id=_get_next_user_id(db),
        email=email,
        name=name,
        hashed_password=hash_password(password),
        is_active=True,
        role="member",
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def login_user(
    db: Session,
    email: str,
    password: str,
):
    user = db.scalar(
        select(User).where(User.email == email)
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="User is inactive",
        )

    if not user.hashed_password:
        raise HTTPException(
            status_code=401,
            detail="Password is not configured",
        )

    if not verify_password(
        password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "email": user.email,
    }
