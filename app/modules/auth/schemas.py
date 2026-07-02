from pydantic import BaseModel, EmailStr, Field

from app.modules.users.schemas import UserCreate, UserRead


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"  # noqa: S105 - OAuth token type label, not a secret


class RegisterResponse(BaseModel):
    user: UserRead
    tokens: TokenPair


class RegisterRequest(UserCreate):
    pass


class RefreshRequest(BaseModel):
    refresh_token: str


class EmailTokenRequest(BaseModel):
    token: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str = Field(min_length=12, max_length=128)
