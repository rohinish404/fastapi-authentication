from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    PROJECT_NAME: str = "Task Management API"
    VERSION: str = "v1"
    API_PREFIX: str = f"/api/{VERSION}"

    JWT_SECRET_KEY: str = Field(..., min_length=32)
    JWT_REFRESH_SECRET_KEY: str = Field(..., min_length=32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"]
    )

    DATABASE_URL: str = Field(default="sqlite:///./task_management.db")

    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60

    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "app.log"

    CSRF_SECRET_KEY: str = Field(..., min_length=32)
    CSRF_TOKEN_EXPIRATION: int = 3600

    ENVIRONMENT: str = Field(default="development")

    COOKIE_SECURE: bool = Field(default=False)
    COOKIE_SAMESITE: str = Field(default="lax")

    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        if not self.JWT_SECRET_KEY or self.JWT_SECRET_KEY == "None":
            raise ValueError("JWT_SECRET_KEY must be set and not empty")
        if not self.JWT_REFRESH_SECRET_KEY or self.JWT_REFRESH_SECRET_KEY == "None":
            raise ValueError("JWT_REFRESH_SECRET_KEY must be set and not empty")
        if not self.CSRF_SECRET_KEY or self.CSRF_SECRET_KEY == "None":
            raise ValueError("CSRF_SECRET_KEY must be set and not empty")


settings = Settings()
