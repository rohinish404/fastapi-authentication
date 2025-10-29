from typing import Optional
from pydantic import BaseModel, Field, EmailStr, field_validator
from datetime import datetime
from app.core.security import validate_password_strength, validate_username


class UserAuth(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(
        ..., min_length=8, max_length=128, description="User password"
    )

    @field_validator("username")
    @classmethod
    def validate_username_format(cls, v: str) -> str:
        is_valid, error_msg = validate_username(v)
        if not is_valid:
            raise ValueError(error_msg)
        return v

    @field_validator("password")
    @classmethod
    def validate_password_complexity(cls, v: str) -> str:
        is_valid, error_msg = validate_password_strength(v)
        if not is_valid:
            raise ValueError(error_msg)
        return v


class UserLogin(BaseModel):
    username: str = Field(..., description="Username")
    password: str = Field(
        ..., min_length=5, max_length=128, description="User password"
    )


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenSchema(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None


class Token(BaseModel):
    access_token: str
    token_type: str


class PromoteUserRequest(BaseModel):
    user_id: int = Field(..., gt=0, description="ID of the user to promote")


class RefreshTokenRequest(BaseModel):
    token: str = Field(..., description="Refresh token")
