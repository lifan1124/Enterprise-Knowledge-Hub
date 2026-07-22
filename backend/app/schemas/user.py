from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class UserPublic(BaseModel):
    id: str
    email: EmailStr
    name: str
    role: str
    is_active: bool


class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=50)
    password: str | None = Field(default=None, min_length=8)
    role: Literal["member", "editor", "admin"] = "member"


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=8)
    new_password: str = Field(min_length=8)


class UserAdminUpdate(BaseModel):
    role: Literal["member", "editor", "admin"]
    is_active: bool


class PasswordResetRequest(BaseModel):
    new_password: str = Field(min_length=8)
