from typing import Optional
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from app.core.security import sanitize_input


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(
        None, max_length=2000, description="Task description"
    )
    completed: bool = Field(False, description="Task completion status")

    @field_validator("title")
    @classmethod
    def sanitize_title(cls, v: str) -> str:
        sanitized = sanitize_input(v, max_length=200)
        if not sanitized or len(sanitized.strip()) == 0:
            raise ValueError("Title cannot be empty after sanitization")
        return sanitized

    @field_validator("description")
    @classmethod
    def sanitize_description(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return sanitize_input(v, max_length=2000)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(
        None, min_length=1, max_length=200, description="Task title"
    )
    description: Optional[str] = Field(
        None, max_length=2000, description="Task description"
    )
    completed: Optional[bool] = Field(None, description="Task completion status")

    @field_validator("title")
    @classmethod
    def sanitize_title(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        sanitized = sanitize_input(v, max_length=200)
        if not sanitized or len(sanitized.strip()) == 0:
            raise ValueError("Title cannot be empty after sanitization")
        return sanitized

    @field_validator("description")
    @classmethod
    def sanitize_description(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return sanitize_input(v, max_length=2000)


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
