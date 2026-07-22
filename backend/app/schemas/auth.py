from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    name: str = Field(min_length=1, max_length=50)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    email: EmailStr


class RegisterResponse(BaseModel):
    id: str
    email: EmailStr
    name: str
    message: str


class MessageResponse(BaseModel):
    message: str
