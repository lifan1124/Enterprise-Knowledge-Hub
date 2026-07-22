from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.rate_limit import check_rate_limit
from app.core.security import get_current_user
from app.core.token_store import revoke_token
from app.db.session import get_db
from app.models import User
from app.schemas.auth import (
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
)
from app.services.auth_service import login_user, register_user

router = APIRouter(prefix="/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
    _: None = Depends(check_rate_limit),
):
    return login_user(
        db=db,
        email=str(payload.email),
        password=payload.password,
    )


@router.post("/register", response_model=RegisterResponse)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
    _: None = Depends(check_rate_limit),
):
    user = register_user(
        db=db,
        email=str(payload.email),
        password=payload.password,
        name=payload.name,
    )

    if user is None:
        raise HTTPException(
            status_code=400,
            detail="User email already exists",
        )

    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "message": "User registered successfully",
    }


@router.post("/logout", response_model=MessageResponse)
def logout(
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
):
    revoke_token(token)
    return {"message": "Logged out successfully"}
